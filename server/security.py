import os
from fastapi import HTTPException, Request
from dotenv import load_dotenv
load_dotenv()
def require_api_key(request: Request) -> None:
    api_key = os.getenv("LECTURE_AGENT_API_KEY", "").strip()
    header = os.getenv("LECTURE_AGENT_API_KEY_HEADER", "X-API-Key").strip()
    if not api_key:
        return
    got = request.headers.get(header)
    if got != api_key:
        raise HTTPException(
            status_code=401,
            detail=f"Missing or invalid API key. Provide header '{header}'."
        )