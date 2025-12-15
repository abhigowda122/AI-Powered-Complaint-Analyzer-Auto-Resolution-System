"""User API Routes"""
from fastapi import APIRouter, Depends, HTTPException, status
from app.database.mongodb import get_database
from app.api.routes.auth import get_current_user

router = APIRouter()

@router.get("/me")
async def get_user_profile(current_user = Depends(get_current_user)):
    """Get current user profile"""
    return {"success": True, "data": current_user}

@router.get("/complaints")
async def get_user_complaints(
    current_user = Depends(get_current_user),
    db = Depends(get_database)
):
    """Get user's complaints"""
    complaints = await db.complaints.find({"user_id": str(current_user["_id"])}).to_list(100)
    return {"success": True, "data": complaints}
