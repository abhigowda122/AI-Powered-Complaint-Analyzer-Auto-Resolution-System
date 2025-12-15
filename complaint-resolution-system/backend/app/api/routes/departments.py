"""Department API Routes"""
from fastapi import APIRouter, Depends
from typing import List
from app.database.mongodb import get_database

router = APIRouter()

@router.get("/")
async def list_departments(db = Depends(get_database)):
    """List all departments"""
    departments = [
        {"id": "1", "name": "Electrical Department", "category": "Electricity"},
        {"id": "2", "name": "Water Department", "category": "Water Supply"},
        {"id": "3", "name": "Public Works Department", "category": "Road & Infrastructure"},
        {"id": "4", "name": "Logistics Department", "category": "Delivery Issue"},
        {"id": "5", "name": "Quality Assurance", "category": "Product Defect"},
        {"id": "6", "name": "Security & Fraud Department", "category": "Fraud & Scam"},
        {"id": "7", "name": "Finance Department", "category": "Payment Issue"},
        {"id": "8", "name": "Operations Department", "category": "Service Delay"},
        {"id": "9", "name": "Customer Service", "category": "Customer Support"},
    ]
    return {"success": True, "data": departments}

@router.get("/{dept_id}/stats")
async def get_department_stats(dept_id: str, db = Depends(get_database)):
    """Get department statistics"""
    return {"success": True, "data": {"total": 0, "resolved": 0, "pending": 0}}
