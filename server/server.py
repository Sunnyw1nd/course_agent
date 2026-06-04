import os
from typing import Any, Dict, List, Literal, Optional
from fastapi import FastAPI,Depends
from pydantic import BaseModel, Field
from agent.retriever import retrieve_multi
from agent.router import route
from agent.llm import call_llm
from agent.prompts import STUDENT_QA_PROMPT, PRACTICE_GUIDE_PROMPT
from agent.question_store import log_question
from server.security import require_api_key
from server.version import VERSION

# -------------------------
# 配置：sources 返回策略
# none     -> 不返回 sources
# metadata -> 仅返回 source 标识（文件名等）
# snippet  -> 返回受控摘录（默认截断）
# -------------------------
from agent.auth.jwt_auth import JwtConfig, require_student

def _jwt_cfg() -> JwtConfig:
    secret = os.getenv("JWT_SECRET", "").strip()
    if not secret:
        raise RuntimeError("JWT_SECRET is not set")
    return JwtConfig(
        secret=secret,
        alg=os.getenv("JWT_ALG", "HS256"),
        expire_minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "720")),
    )


SOURCES_MODE: Literal["none", "metadata", "snippet"] = (
    os.getenv("SOURCES_MODE", "metadata").lower()  # type: ignore[assignment]
)
MAX_SNIPPET_CHARS = int(os.getenv("MAX_SNIPPET_CHARS", "200"))

app = FastAPI(title="Lecture Agent Server", version=VERSION)

from server.auth_api import router as auth_router
from server.teacher_admin_api import router as teacher_router
app.include_router(auth_router)
app.include_router(teacher_router)

from server.teacher_analytics_api import router as teacher_analytics_router
app.include_router(teacher_analytics_router)

from server.teacher_ui import router as teacher_ui_router
app.include_router(teacher_ui_router)
from server.student_ui import router as student_ui_router
app.include_router(student_ui_router)
# -------------------------
# 请求/响应模型
# -------------------------
class StudentQARequest(BaseModel):
    question: str = Field(..., min_length=1)
    top_k: int = Field(default=3, ge=1, le=10)
    # student_id: Optional[str] = None
    session_id: Optional[str] = None


class SourceItem(BaseModel):
    source: str
    content: Optional[str] = None


class StudentQAResponse(BaseModel):
    answer: str
    sources: Optional[List[SourceItem]] = None


class StudentPracticeRequest(BaseModel):
    topic: str = Field(..., min_length=1)
    # student_id: Optional[str] = None
    session_id: Optional[str] = None


class StudentPracticeResponse(BaseModel):
    guide: str


# -------------------------
# 启动时预加载向量库
# -------------------------
@app.on_event("startup")
def _startup_warmup() -> None:
    # 0) init MySQL tables
    try:
        from agent.db import init_tables
        init_tables()
    except Exception:
        pass

    try:
        from agent.db_students import init_students_table
        init_students_table()
    except Exception:
        pass

    from agent.retriever import _ensure_model
    _ensure_model()
    from agent.router import route
    # 触发一次 profile 加载（用一个无关 query）
    try:
        route("warmup", top_n=1)
    except Exception:
        pass


# -------------------------
# 工具函数：sources 输出策略
# -------------------------
def _shape_sources(retrieved_docs: List[Dict[str, Any]]) -> Optional[List[SourceItem]]:
    if SOURCES_MODE == "none":
        return None

    if SOURCES_MODE == "metadata":
        return [SourceItem(source=d.get("source", "unknown")) for d in retrieved_docs]

    # snippet
    shaped: List[SourceItem] = []
    for d in retrieved_docs:
        text = d.get("content", "") or ""
        snippet = text[:MAX_SNIPPET_CHARS]
        shaped.append(SourceItem(source=d.get("source", "unknown"), content=snippet))
    return shaped


# -------------------------
# 学生端：课程问答（RAG）
# -------------------------
@app.post("/student/qa", response_model=StudentQAResponse, dependencies=[Depends(require_api_key)])
def student_qa(req: StudentQARequest, identity=Depends(require_student(_jwt_cfg()))):
    # student_id = str(identity["student_id"])
    student_no = identity["student_no"]
    # 1) 检索
    kbs = route(req.question, top_n=2)  # 推荐 Top-2 更稳
    retrieved_docs = retrieve_multi(
        req.question,
        kbs=kbs,
        top_k_each=max(3, req.top_k),
        top_k_total=req.top_k,
    )
    # 2) 拼接上下文（服务端内部使用完整 chunk）
    context_text = ""
    for doc in retrieved_docs:
        context_text += f"【来源：{doc['source']}】\n{doc['content']}\n\n"

    # 3) Prompt
    prompt = STUDENT_QA_PROMPT.format(
        context=context_text.strip(),
        question=req.question
    )
    messages = [{"role": "user", "content": prompt}]

    # 4) LLM
    answer = call_llm(messages)

    # 5) best-effort 记录问题（MySQL 优先，失败 JSONL）
    try:
        sources_for_log = _shape_sources(retrieved_docs)
        log_question(
            mode="qa",
            question=req.question,
            answer=answer,
            student_id= str(identity["student_id"]),
            student_no = student_no,
            session_id= req.session_id,
            sources=[s.model_dump() for s in sources_for_log] if sources_for_log else None)
    except Exception:
        pass

    return StudentQAResponse(
        answer=answer,
        sources=_shape_sources(retrieved_docs)
    )


# -------------------------
# 学生端：实践指导生成
# -------------------------
@app.post("/student/practice", response_model=StudentPracticeResponse,dependencies=[Depends(require_api_key)])
def student_practice(req: StudentPracticeRequest, identity=Depends(require_student(_jwt_cfg()))):
    # student_id = str(identity["student_id"])
    student_no = identity["student_no"]
    prompt = PRACTICE_GUIDE_PROMPT.format(topic=req.topic)
    messages = [{"role": "user", "content": prompt}]
    guide = call_llm(messages)

    try:
        log_question(
            mode="practice",
            question=req.topic,
            answer=guide,
            sources=None,
            student_id= str(identity["student_id"]),
            student_no= student_no,
            session_id= req.session_id
        )
    except Exception:
        pass

    return StudentPracticeResponse(guide=guide)


# -------------------------
# 健康检查（部署时很有用）
# -------------------------
@app.get("/healthz")
def healthz() -> Dict[str, Any]:
    api_key = os.getenv("LECTURE_AGENT_API_KEY", "").strip()
    header = os.getenv("LECTURE_AGENT_API_KEY_HEADER", "X-API-Key").strip()
    return {
        "status": "ok",
        "version": VERSION,
        "api_key_enabled": bool(api_key),
        "api_key_header": header,
    }
