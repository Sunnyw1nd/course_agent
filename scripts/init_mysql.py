from __future__ import annotations

import os
import sys
from pathlib import Path

import pymysql
from dotenv import load_dotenv


ROOT = Path(__file__).resolve().parent.parent
ENV_PATH = ROOT / ".env"

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _load_env() -> None:
    load_dotenv(dotenv_path=ENV_PATH)


def _cfg() -> dict[str, object]:
    host = os.getenv("MYSQL_HOST", "127.0.0.1")
    port = int(os.getenv("MYSQL_PORT", "3306"))
    user = os.getenv("MYSQL_USER", "course_agent")
    password = os.getenv("MYSQL_PASSWORD", "")
    db = os.getenv("MYSQL_DB", "course_agent")
    charset = os.getenv("MYSQL_CHARSET", "utf8mb4")

    if not password:
        raise RuntimeError("Missing MYSQL_PASSWORD. Please set it in .env first.")

    return {
        "host": host,
        "port": port,
        "user": user,
        "password": password,
        "db": db,
        "charset": charset,
    }


def _create_database(cfg: dict[str, object]) -> None:
    conn = pymysql.connect(
        host=str(cfg["host"]),
        port=int(cfg["port"]),
        user=str(cfg["user"]),
        password=str(cfg["password"]),
        charset=str(cfg["charset"]),
        autocommit=False,
        cursorclass=pymysql.cursors.DictCursor,
    )
    try:
        with conn.cursor() as cur:
            cur.execute(
                f"CREATE DATABASE IF NOT EXISTS `{cfg['db']}` CHARACTER SET {cfg['charset']}"
            )
        conn.commit()
    finally:
        conn.close()


def main() -> None:
    _load_env()
    cfg = _cfg()

    print(f"[INFO] Using env file: {ENV_PATH}")
    print(
        "[INFO] Connecting to MySQL "
        f"{cfg['user']}@{cfg['host']}:{cfg['port']} / database={cfg['db']}"
    )

    _create_database(cfg)
    print(f"[OK] Database `{cfg['db']}` is ready.")

    # Reuse the exact DDL already defined by the project.
    from agent.db import init_tables
    from agent.db_students import init_students_table

    init_tables()
    init_students_table()

    print("[OK] Tables are ready:")
    print("      - student_questions")
    print("      - students")


if __name__ == "__main__":
    main()
