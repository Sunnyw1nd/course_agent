from __future__ import annotations
import os
import csv
import io
from typing import List, Optional
from fastapi import APIRouter, Header, HTTPException, UploadFile, File, Depends
from pydantic import BaseModel
from server.security import require_api_key
from agent.db_students import (
    init_students_table,
    upsert_student,
    set_student_password,
    set_student_active,
    list_students,
)
from agent.auth.password import hash_password
from agent.db import is_mysql_configured
router = APIRouter(
    prefix="/teacher",
    tags=["teacher-admin"],
    dependencies=[Depends(require_api_key)]
)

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


class StudentIn(BaseModel):
    student_no: str
    display_name: str
    password: str
    is_active: bool = True

class ImportResp(BaseModel):
    created: int
    updated: int
    total: int

@router.post("/students/init")
def init_students(x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key")):
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)
    init_students_table()
    return {"ok": True}

@router.post("/students/import_json", response_model=ImportResp)
def import_students_json(
    items: List[StudentIn],
    x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key"),
):
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)
    init_students_table()

    created = 0
    updated = 0
    for it in items:
        ph = hash_password(it.password)
        c, _sid = upsert_student(
            student_no=it.student_no.strip(),
            display_name=it.display_name.strip(),
            password_hash=ph,
            is_active=1 if it.is_active else 0,
        )
        if c:
            created += 1
        else:
            updated += 1
    return ImportResp(created=created, updated=updated, total=len(items))

@router.post("/students/import_csv", response_model=ImportResp)
async def import_students_csv(
    file: UploadFile = File(...),
    x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key"),
):
    """
    CSV 格式（带表头）：
    student_no,display_name,password,is_active
    20250001,张三,InitPass123,1
    """
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)
    init_students_table()

    raw = await file.read()
    text = raw.decode("utf-8-sig", errors="replace")
    reader = csv.DictReader(io.StringIO(text))

    created = 0
    updated = 0
    total = 0
    for row in reader:
        total += 1
        student_no = (row.get("student_no") or "").strip()
        display_name = (row.get("display_name") or "").strip() or student_no
        password = (row.get("password") or "").strip()
        is_active = (row.get("is_active") or "1").strip() not in ("0", "false", "False")

        if not student_no or not password:
            continue

        ph = hash_password(password)
        c, _sid = upsert_student(student_no, display_name, ph, 1 if is_active else 0)
        if c:
            created += 1
        else:
            updated += 1

    return ImportResp(created=created, updated=updated, total=total)

class ResetPwdReq(BaseModel):
    student_no: str
    new_password: str

@router.post("/students/reset_password")
def reset_password(
    req: ResetPwdReq,
    x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key"),
):
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)
    ph = hash_password(req.new_password)
    ok = set_student_password(req.student_no.strip(), ph)
    if not ok:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"ok": True}

class ActiveReq(BaseModel):
    student_no: str
    active: bool

@router.post("/students/set_active")
def set_active(
    req: ActiveReq,
    x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key"),
):
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)
    ok = set_student_active(req.student_no.strip(), req.active)
    if not ok:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"ok": True}

@router.get("/students")
def get_students(
    limit: int = 200,
    x_teacher_key: Optional[str] = Header(default=None, alias="X-Teacher-Key"),
):
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    _require_teacher_key(x_teacher_key)
    return {"ok": True, "items": list_students(limit=limit)}