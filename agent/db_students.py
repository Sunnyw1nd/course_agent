from __future__ import annotations
from typing import Optional, List, Dict, Any, Tuple
import pymysql

# TODO: 把这里替换成你项目里已有的连接获取函数
from agent.db import get_mysql_conn  # 例如：返回 pymysql connection

def init_students_table() -> None:
    sql = """
    CREATE TABLE IF NOT EXISTS students (
      id BIGINT PRIMARY KEY AUTO_INCREMENT,
      student_no VARCHAR(64) NOT NULL UNIQUE,
      display_name VARCHAR(128) NOT NULL,
      password_hash VARCHAR(255) NOT NULL,
      is_active TINYINT NOT NULL DEFAULT 1,
      created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
    finally:
        conn.close()

def get_student_by_no(student_no: str) -> Optional[Dict[str, Any]]:
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, student_no, display_name, password_hash, is_active FROM students WHERE student_no=%s",
                (student_no,),
            )
            row = cur.fetchone()
            if not row:
                return None
            # 兼容 dict cursor / tuple cursor
            if isinstance(row, dict):
                return row
            # tuple
            return {
                "id": row[0],
                "student_no": row[1],
                "display_name": row[2],
                "password_hash": row[3],
                "is_active": row[4],
            }
    except pymysql.err.ProgrammingError as e:
        # 1146: Table doesn't exist
        if getattr(e, "args", [None])[0] == 1146:
            raise RuntimeError("students table not found. Run init_students_table() or restart server to auto-init.")
        raise
    finally:
        conn.close()

def create_student(student_no: str, display_name: str, password_hash: str, is_active: int = 1) -> int:
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO students(student_no, display_name, password_hash, is_active) VALUES(%s,%s,%s,%s)",
                (student_no, display_name, password_hash, is_active),
            )
            new_id = cur.lastrowid
        conn.commit()
        return int(new_id)
    finally:
        conn.close()

def upsert_student(student_no: str, display_name: str, password_hash: Optional[str], is_active: int = 1) -> Tuple[bool, int]:
    """
    返回 (created, id)
    - 若存在：更新 display_name/is_active，若 password_hash 非空则更新密码
    - 若不存在：插入
    """
    existing = get_student_by_no(student_no)
    if not existing:
        if not password_hash:
            raise ValueError("password_hash is required when creating student")
        sid = create_student(student_no, display_name, password_hash, is_active=is_active)
        return True, sid

    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            if password_hash:
                cur.execute(
                    "UPDATE students SET display_name=%s, password_hash=%s, is_active=%s WHERE student_no=%s",
                    (display_name, password_hash, is_active, student_no),
                )
            else:
                cur.execute(
                    "UPDATE students SET display_name=%s, is_active=%s WHERE student_no=%s",
                    (display_name, is_active, student_no),
                )
        conn.commit()
    finally:
        conn.close()
    return False, int(existing["id"])

def set_student_password(student_no: str, password_hash: str) -> bool:
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE students SET password_hash=%s WHERE student_no=%s", (password_hash, student_no))
            ok = cur.rowcount > 0
        conn.commit()
        return ok
    finally:
        conn.close()

def set_student_active(student_no: str, active: bool) -> bool:
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute("UPDATE students SET is_active=%s WHERE student_no=%s", (1 if active else 0, student_no))
            ok = cur.rowcount > 0
        conn.commit()
        return ok
    finally:
        conn.close()

def list_students(limit: int = 200) -> List[Dict[str, Any]]:
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, student_no, display_name, is_active, created_at FROM students ORDER BY id DESC LIMIT %s",
                (int(limit),),
            )
            rows = cur.fetchall() or []
            if rows and isinstance(rows[0], dict):
                return rows
            out = []
            for r in rows:
                out.append({"id": r[0], "student_no": r[1], "display_name": r[2], "is_active": r[3], "created_at": r[4]})
            return out
    finally:
        conn.close()