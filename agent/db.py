import os
from dotenv import load_dotenv
import pymysql

load_dotenv()

def is_mysql_configured() -> bool:
    # 只检查最关键的密码；你也可以扩展检查 host/user/db
    return bool(os.getenv("MYSQL_PASSWORD", "").strip())


def get_mysql_conn():
    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "course_agent")
    password = os.getenv("MYSQL_PASSWORD", "")
    db = os.getenv("MYSQL_DB", "course_agent")
    charset = os.getenv("MYSQL_CHARSET", "utf8mb4")

    if not password:
        raise RuntimeError("Missing MYSQL_PASSWORD. Please set it in .env")

    return pymysql.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        database=db,
        charset=charset,
        autocommit=False,
        cursorclass=pymysql.cursors.DictCursor
    )

def init_tables():
    sql = """
    CREATE TABLE IF NOT EXISTS student_questions (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    student_id VARCHAR(64) NULL,
    student_no VARCHAR(64) NULL,
    session_id VARCHAR(64) NULL,
    mode VARCHAR(16) NOT NULL,
    question TEXT NOT NULL,
    answer MEDIUMTEXT NULL,
    sources JSON NULL,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    KEY idx_created_at (created_at),
    KEY idx_student_id (student_id),
    KEY idx_student_no (student_no)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
    """
    conn = get_mysql_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(sql)
        conn.commit()
    finally:
        conn.close()
