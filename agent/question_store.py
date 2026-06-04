import os
import json
from datetime import datetime
from typing import Any, List, Optional, Dict
from dotenv import load_dotenv

load_dotenv()

def _backend() -> str:
    return os.getenv("QUESTION_LOG_BACKEND", "auto").lower()

def _local_path() -> str:
    return os.getenv("LOCAL_QUESTION_LOG_PATH", "data/question_logs.jsonl")

def append_local_jsonl(record: Dict[str, Any]) -> None:
    path = _local_path()
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")

def try_mysql_log(record: Dict[str, Any]) -> None:
    from agent.db import get_mysql_conn

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            sources_obj = record.get("sources")
            sources_json = json.dumps(sources_obj, ensure_ascii=False) if sources_obj is not None else None

            cur.execute("""
                INSERT INTO student_questions
                    (student_id, student_no, session_id, mode, question, answer, sources)
                VALUES (%s, %s, %s, %s, %s, %s, CAST(%s AS JSON))
            """, (
                record.get("student_id"),
                record.get("student_no"),
                record.get("session_id"),
                record.get("mode"),
                record.get("question"),
                record.get("answer"),
                sources_json,
            ))
        conn.commit()
    finally:
        conn.close()


def log_question(
    *,
    mode: str,
    question: str,
    answer: Optional[str] = None,
    sources: Optional[List[Dict[str, Any]]] = None,
    student_id: Optional[str] = None,
    student_no: Optional[str] = None,
    session_id: Optional[str] = None
) -> None:
    record = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "mode": mode,
        "question": question,
        "answer": answer,
        "sources": sources,
        "student_id": student_id,
        "student_no": student_no,
        "session_id": session_id,
    }

    backend = _backend()

    if backend == "off":
        return

    if backend == "local":
        append_local_jsonl(record)
        return

    if backend == "mysql":
        try_mysql_log(record)
        return

    # auto: 先 MySQL，失败则写本地
    try:
        try_mysql_log(record)
    except Exception:
        append_local_jsonl(record)


def fetch_questions_local(limit: int = 200) -> List[str]:
    path = _local_path()
    if not os.path.exists(path):
        return []
    questions = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                q = obj.get("question")
                if q:
                    questions.append(q)
            except Exception:
                continue
    return questions[-limit:]
