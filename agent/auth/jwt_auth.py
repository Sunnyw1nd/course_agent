from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Dict, Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

@dataclass(frozen=True)
class JwtConfig:
    secret: str
    alg: str = "HS256"
    expire_minutes: int = 720

def _utcnow() -> datetime:
    return datetime.now(timezone.utc)

def create_access_token(payload: Dict[str, Any], cfg: JwtConfig) -> str:
    now = _utcnow()
    exp = now + timedelta(minutes=cfg.expire_minutes)
    to_encode = {
        **payload,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    return jwt.encode(to_encode, cfg.secret, algorithm=cfg.alg)

def decode_token(token: str, cfg: JwtConfig) -> Dict[str, Any]:
    try:
        return jwt.decode(token, cfg.secret, algorithms=[cfg.alg])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

bearer = HTTPBearer(auto_error=True)

def require_student(cfg: JwtConfig):
    """
    返回 FastAPI dependency：校验 Bearer JWT，并返回 student_id, student_no
    """
    async def _dep(creds: HTTPAuthorizationCredentials = Depends(bearer)) -> Dict[str, Any]:
        data = decode_token(creds.credentials, cfg)
        if data.get("sub") != "student":
            raise HTTPException(status_code=401, detail="Invalid subject")
        sid = data.get("student_id")
        sno = data.get("student_no")
        if not sid or not sno:
            raise HTTPException(status_code=401, detail="Invalid token claims")
        return {"student_id": int(sid), "student_no": str(sno)}
    return _dep