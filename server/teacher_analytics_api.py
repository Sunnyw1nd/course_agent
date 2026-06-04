from __future__ import annotations

import os
import json
from typing import Optional, List, Dict, Any, Literal
from datetime import datetime

import numpy as np
import faiss
from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field

from server.security import require_api_key
from agent.db import get_mysql_conn
from agent.retriever import _ensure_model
from agent.llm import call_llm_fallback
from agent.prompts import TEACHER_CLUSTER_PROMPT
from agent.db import is_mysql_configured

router = APIRouter(
    prefix="/teacher",
    tags=["teacher-analytics"],
    dependencies=[Depends(require_api_key)],
)

def _to_iso(dt_val: Any) -> str:
    if isinstance(dt_val, datetime):
        # 如果你数据库存的是本地时间而非 UTC，不建议加 Z；这里先不加 Z
        return dt_val.isoformat(timespec="seconds")
    return str(dt_val)

def _require_teacher_key(x_teacher_key: Optional[str]) -> None:
    expect = os.getenv("TEACHER_API_KEY", "")
    if not expect:
        raise RuntimeError("TEACHER_API_KEY is not set")
    if not x_teacher_key:
        raise HTTPException(
            status_code=401,
            detail="Missing teacher key. Provide header 'X-Teacher-Key'."
        )
    if x_teacher_key != expect:
        raise HTTPException(status_code=401, detail="Invalid teacher key.")



# -------------------------
# /teacher/questions
# -------------------------
class QuestionItem(BaseModel):
    id: int
    created_at: str
    mode: str
    student_id: Optional[str] = None
    student_no: Optional[str] = None
    session_id: Optional[str] = None
    question: str
    answer: Optional[str] = None


@router.get("/questions")
def teacher_questions(
    limit: int = 200,
    mode: Optional[Literal["qa", "practice"]] = None,
    student_no: Optional[str] = None,
    since_id: Optional[int] = None,
    until_id: Optional[int] = None,
    order: Literal["asc", "desc"] = "desc",
    x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key"),
):
    """
    分页/过滤读取提问记录（MySQL）。
    - since_id: id > since_id
    - until_id: id <= until_id
    """
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)

    limit = max(1, min(int(limit), 1000))

    where = []
    params: List[Any] = []

    if mode:
        where.append("mode=%s")
        params.append(mode)

    if student_no:
        where.append("student_no=%s")
        params.append(student_no)

    if since_id is not None:
        where.append("id > %s")
        params.append(int(since_id))

    if until_id is not None:
        where.append("id <= %s")
        params.append(int(until_id))

    where_sql = (" WHERE " + " AND ".join(where)) if where else ""
    order_sql = "ASC" if order == "asc" else "DESC"

    sql = f"""
        SELECT id, created_at, mode, student_id, student_no, session_id, question, answer
        FROM student_questions
        {where_sql}
        ORDER BY id {order_sql}
        LIMIT %s
    """
    params.append(limit)

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, tuple(params))
            rows = cur.fetchall() or []
    finally:
        conn.close()

    items: List[Dict[str, Any]] = []
    for r in rows:
        # DictCursor
        items.append(
            QuestionItem(
                id=int(r["id"]),
                created_at=_to_iso(r["created_at"]),
                mode=str(r["mode"]),
                student_id=r.get("student_id"),
                student_no=r.get("student_no"),
                session_id=r.get("session_id"),
                question=str(r["question"]),
                answer=r.get("answer"),
            ).model_dump()
        )

    return {"ok": True, "items": items}


# -------------------------
# /teacher/cluster
# -------------------------
class ClusterReq(BaseModel):
    limit: int = Field(default=200, ge=10, le=2000)
    mode: Optional[Literal["qa", "practice"]] = None
    student_no: Optional[str] = None

    # 聚类参数
    k: int = Field(default=8, ge=2, le=50)
    reps_per_cluster: int = Field(default=3, ge=1, le=10)

    # LLM 命名（可选）
    use_llm_label: bool = False


class ClusterRep(BaseModel):
    id: int
    question: str
    student_no: Optional[str] = None
    created_at: str


class ClusterOut(BaseModel):
    cluster_id: int
    size: int

    # 标题（必有：LLM 或 rule-based）
    title: str

    # LLM 结构化摘要（若没启用/失败则为 None 或空）
    keywords: Optional[List[str]] = None
    misconceptions: Optional[List[str]] = None
    suggestions: Optional[List[str]] = None

    # "cluster_key" | "main_key" | "none"
    llm_label_source: str = "none"
    llm_parse_ok: bool = False

    representatives: List[ClusterRep]


def _rule_title(text: str) -> str:
    t = (text or "").strip().replace("\n", " ")
    if not t:
        return "综合概念混淆"
    return t[:20]


def _safe_list_str(x: Any, max_items: int) -> Optional[List[str]]:
    if not isinstance(x, list):
        return None
    out: List[str] = []
    for it in x[:max_items]:
        if isinstance(it, str):
            s = it.strip()
            if s:
                out.append(s)
    return out if out else None


def _try_llm_label(reps: List[Dict[str, Any]]) -> tuple[Optional[Dict[str, Any]], str, bool]:
    """
    返回 (parsed_json_or_none, used_source, parse_ok)
    """
    q_block = "\n".join([f"- {x['question']}" for x in reps[:5] if x.get("question")])
    prompt = TEACHER_CLUSTER_PROMPT.format(questions=q_block)

    content, used = call_llm_fallback(
        [{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=300,
    )

    if not content:
        return None, used, False

    try:
        obj = json.loads(content.strip())
        if not isinstance(obj, dict):
            return None, used, False
        return obj, used, True
    except Exception:
        return None, used, False


@router.post("/cluster")
def teacher_cluster(
    req: ClusterReq,
    x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key"),
):
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)

    # 1) 拉数据
    conn = get_mysql_conn()
    rows: List[Dict[str, Any]]
    try:
        where = []
        params: List[Any] = []

        if req.mode:
            where.append("mode=%s")
            params.append(req.mode)
        if req.student_no:
            where.append("student_no=%s")
            params.append(req.student_no)

        where_sql = (" WHERE " + " AND ".join(where)) if where else ""
        sql = f"""
            SELECT id, created_at, question, student_no
            FROM student_questions
            {where_sql}
            ORDER BY id DESC
            LIMIT %s
        """
        params.append(int(req.limit))

        with conn.cursor() as cur:
            cur.execute(sql, tuple(params))
            rows = cur.fetchall() or []
    finally:
        conn.close()

    if len(rows) < req.k:
        raise HTTPException(
            status_code=400,
            detail=f"Not enough questions to cluster: got {len(rows)}, need >= k ({req.k})",
        )

    questions = [r["question"] for r in rows]

    # 2) embedding（复用 bge-base-zh-v1.5）
    model = _ensure_model()
    X = model.encode(questions, show_progress_bar=False)
    X = np.asarray(X, dtype=np.float32)

    # 3) KMeans（faiss）
    k = int(req.k)
    d = X.shape[1]
    kmeans = faiss.Kmeans(d, k, niter=25, verbose=False, seed=42)
    kmeans.train(X)
    centroids = kmeans.centroids  # (k, d)

    # 4) 为每个样本分配最近中心
    index = faiss.IndexFlatL2(d)
    index.add(centroids)
    D, I = index.search(X, 1)

    labels = I.reshape(-1).tolist()
    dists = D.reshape(-1).tolist()

    # 5) 按簇聚合并选代表问题（离中心最近）
    clusters: Dict[int, List[Dict[str, Any]]] = {i: [] for i in range(k)}
    for i, (lab, dist) in enumerate(zip(labels, dists)):
        r = rows[i]
        clusters[int(lab)].append(
            {
                "id": int(r["id"]),
                "created_at": _to_iso(r["created_at"]),
                "question": r["question"],
                "student_no": r.get("student_no"),
                "dist": float(dist),
            }
        )

    outs: List[ClusterOut] = []
    for cid in range(k):
        items = clusters[cid]
        if not items:
            continue

        items.sort(key=lambda x: x["dist"])
        reps = items[: int(req.reps_per_cluster)]

        # rule-based title 兜底
        title = _rule_title(reps[0]["question"])
        keywords = None
        misconceptions = None
        suggestions = None
        llm_source = "none"
        parse_ok: bool = False

        # 6) 可选：LLM 命名与摘要（override + fallback 已在 call_llm_fallback 内处理）
        if req.use_llm_label:
            obj, used, parse_ok = _try_llm_label(reps)
            if used in ("cluster_key", "main_key"):
                llm_source = used
            if obj and parse_ok:
                t = str(obj.get("title", "")).strip()
                if t:
                    title = t[:40]  # 你也可以继续限制 20
                    llm_source = used

                keywords = _safe_list_str(obj.get("keywords"), 6)
                misconceptions = _safe_list_str(obj.get("misconceptions"), 3)
                suggestions = _safe_list_str(obj.get("suggestions"), 3)

                # 即使 title 缺失，只要解析成功也记录来源，方便调试
                if llm_source == "none" and used in ("cluster_key", "main_key"):
                    llm_source = used

        outs.append(
            ClusterOut(
                cluster_id=cid,
                size=len(items),
                title=title,
                keywords=keywords,
                misconceptions=misconceptions,
                suggestions=suggestions,
                llm_label_source=llm_source,
                llm_parse_ok=parse_ok,
                representatives=[
                    ClusterRep(
                        id=x["id"],
                        question=x["question"],
                        student_no=x.get("student_no"),
                        created_at=x["created_at"],
                    )
                    for x in reps
                ],
            )
        )

    # 按簇大小排序
    outs.sort(key=lambda c: c.size, reverse=True)

    return {"ok": True, "k": k, "clusters": [o.model_dump() for o in outs]}