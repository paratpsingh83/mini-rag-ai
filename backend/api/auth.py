import os
from fastapi import Header, HTTPException

def require_api_key(x_api_key: str | None = Header(default=None)):
    """
    Simple API key guard via header X-API-KEY.
    If no key is set in .env, guard is bypassed.
    """
    expected = os.getenv("API_KEY") or ""
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return True

def _check_api_key(x_api_key: str | None = Header(default=None)):
    """Internal helper to reuse inside routes."""
    expected = os.getenv("API_KEY") or ""
    if expected and x_api_key != expected:
        raise HTTPException(status_code=401, detail="Unauthorized")
