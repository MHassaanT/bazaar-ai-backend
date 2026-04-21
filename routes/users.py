from fastapi import APIRouter, Depends, HTTPException
from firebase_admin import firestore
from firebase_config import db
from middleware.auth_middleware import get_current_user

router = APIRouter(tags=["users"])

@router.post("/users/register")
async def register_user(user = Depends(get_current_user)):
    """
    Called after Firebase Auth signup.
    """
    uid = user["uid"]
    if db is None:
        return {"status": "ok", "user_id": uid, "warning": "db_not_configured"}

    user_ref = db.collection("users").document(uid)
    
    if not user_ref.get().exists:
        user_ref.set({
            "uid": uid,
            "email": user.get("email"),
            "display_name": user.get("name", ""),
            "plan": "free",
            "credits_total": 15,
            "credits_used": 0,
            "credits_remaining": 15,
            "created_at": firestore.SERVER_TIMESTAMP,
            "last_active": firestore.SERVER_TIMESTAMP,
            "subscription": {"status": "inactive", "plan": None},
        })
    
    return {"status": "ok", "user_id": uid}

@router.get("/users/me")
async def get_me(user = Depends(get_current_user)):
    uid = user["uid"]
    
    if db is None:
        return {
            "uid": uid,
            "email": user.get("email"),
            "display_name": user.get("name", ""),
            "plan": "free",
            "credits_total": 15,
            "credits_used": 0,
            "credits_remaining": 15
        }

    user_doc = db.collection("users").document(uid).get()
    
    if not user_doc.exists:
        raise HTTPException(status_code=404, detail="User not found")
        
    return user_doc.to_dict()
