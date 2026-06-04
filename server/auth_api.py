from __future__ import annotations
import os
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from server.security import require_api_key
from agent.db_students import get_student_by_no
from agent.auth.password import verify_password
from agent.auth.jwt_auth import JwtConfig, create_access_token, require_student
from agent.db import is_mysql_configured

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
    dependencies=[Depends(require_api_key)]
)

def _jwt_cfg() -> JwtConfig:
    secret = os.getenv("JWT_SECRET", "").strip()
    if not secret:
        raise RuntimeError("JWT_SECRET is not set")
    return JwtConfig(
        secret=secret,
        alg=os.getenv("JWT_ALG", "HS256"),
        expire_minutes=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "720")),
    )

class LoginReq(BaseModel):
    student_no: str
    password: str

class LoginResp(BaseModel):
    access_token: str
    token_type: str = "bearer"
    display_name: str

@router.post("/login", response_model=LoginResp)
def login(req: LoginReq):
    if not is_mysql_configured():
        raise HTTPException(status_code=503, detail="MySQL not configured. Please set MYSQL_PASSWORD in .env.")
    st = get_student_by_no(req.student_no)
    if not st or int(st.get("is_active", 0)) != 1:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not verify_password(req.password, st["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    cfg = _jwt_cfg()
    token = create_access_token(
        payload={"sub": "student", "student_id": st["id"], "student_no": st["student_no"]},
        cfg=cfg,
    )
    return LoginResp(access_token=token, display_name=st["display_name"])

@router.get("/me")
def me(identity=Depends(require_student(_jwt_cfg()))):
    # 只返回 token 内的 identity，避免每次查库（你也可以查库返回 display_name）
    return {"ok": True, **identity}