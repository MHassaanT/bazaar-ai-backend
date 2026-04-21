from fastapi import HTTPException, Depends, Header
from firebase_admin import auth as firebase_auth
from typing import Optional

async def get_current_user(authorization: Optional[str] = Header(None)):
    """
    FastAPI dependency that verifies Firebase ID token.
    Usage: user = Depends(get_current_user) in any route
    """
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing or invalid authorization header")
    
    token = authorization.split("Bearer ")[1]
    
    try:
        decoded_token = firebase_auth.verify_id_token(token)
        return decoded_token  # Contains uid, email, name
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
