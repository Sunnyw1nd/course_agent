from typing import List, Optional
from agent.db import get_mysql_conn

def fetch_questions(
    *,
    limit: int = 200,
    since_id: Optional[int] = None
) -> List[str]:
    conn = get_mysql_conn()
    limit = max(1, min(int(limit), 2000))
    try:
        with conn.cursor() as cur:
            if since_id is None:
                cur.execute(
                    "SELECT question FROM student_questions ORDER BY id DESC LIMIT %s",
                    (limit,)
                )
            else:
                cur.execute(
                    "SELECT question FROM student_questions WHERE id > %s ORDER BY id ASC LIMIT %s",
                    (since_id, limit)
                )
            rows = cur.fetchall()
            return [r["question"] for r in rows]
    finally:
        conn.close()
