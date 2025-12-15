"""
Complaints API Routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from typing import List, Optional
from datetime import datetime
from bson import ObjectId

from app.models.complaint import (
    ComplaintCreate,
    ComplaintResponse,
    ComplaintListResponse,
    ComplaintUpdate,
    ComplaintTrackingResponse,
    VoiceComplaintCreate,
    ImageComplaintCreate
)
from app.database.mongodb import get_database
from app.services.ml_service import ml_service
from app.core.config import settings
import uuid

router = APIRouter()


def generate_complaint_id() -> str:
    """Generate unique complaint ID"""
    timestamp = datetime.now().strftime("%Y%m%d")
    unique = str(uuid.uuid4())[:8].upper()
    return f"CMP-{timestamp}-{unique}"


@router.post("/", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
async def create_complaint(
    complaint: ComplaintCreate,
    user_id: str = "user123",  # TODO: Get from auth token
    db = Depends(get_database)
):
    """
    Create a new complaint
    
    - **title**: Complaint title (5-200 characters)
    - **description**: Detailed description (10-5000 characters)
    - **category**: Optional category (will be auto-detected if not provided)
    - **location**: Optional location information
    - **attachments**: List of attachment URLs
    """
    
    # Process complaint with AI
    ai_analysis = await ml_service.process_complaint(
        text=f"{complaint.title}. {complaint.description}",
        user_history=None  # TODO: Fetch user history
    )
    
    # Determine department based on category
    department_mapping = {
        "Electricity": "Electrical Department",
        "Water Supply": "Water Department",
        "Road & Infrastructure": "Public Works Department",
        "Delivery Issue": "Logistics Department",
        "Product Defect": "Quality Assurance",
        "Fraud & Scam": "Security & Fraud Department",
        "Payment Issue": "Finance Department",
        "Service Delay": "Operations Department",
        "Customer Support": "Customer Service",
        "Refund Request": "Finance Department",
        "Quality Issue": "Quality Assurance",
        "Safety Concern": "Safety Department",
        "Privacy Violation": "Legal & Compliance",
        "Technical Issue": "Technical Support"
    }
    
    department = department_mapping.get(ai_analysis["category"], "General Department")
    
    # Create complaint document
    complaint_doc = {
        "complaint_id": generate_complaint_id(),
        "user_id": user_id,
        "title": complaint.title,
        "description": complaint.description,
        "category": ai_analysis["category"],
        "sub_category": None,
        "sentiment": ai_analysis["sentiment"],
        "severity": ai_analysis["severity"],
        "status": "Submitted",
        "department": department,
        "location": complaint.location.dict() if complaint.location else None,
        "attachments": complaint.attachments or [],
        "input_type": complaint.input_type,
        "ai_analysis": {
            "category": ai_analysis["category"],
            "category_confidence": ai_analysis["category_confidence"],
            "sentiment": ai_analysis["sentiment"],
            "sentiment_score": ai_analysis["sentiment_score"],
            "severity": ai_analysis["severity"],
            "fake_probability": ai_analysis["fake_probability"],
            "keywords": ai_analysis["keywords"],
            "suggested_action": ai_analysis["suggested_action"],
            "estimated_resolution_time": ai_analysis["estimated_resolution_time"],
        },
        "resolution": {
            "assigned_to": None,
            "assigned_at": None,
            "resolved_at": None,
            "resolution_note": None,
            "auto_response": None
        },
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "is_fake": ai_analysis["is_likely_fake"]
    }
    
    # Generate auto-response if enabled
    if settings.AUTO_RESPONSE_GENERATION:
        auto_response = ml_service.generate_auto_response({
            "complaint_id": complaint_doc["complaint_id"],
            "category": ai_analysis["category"],
            "severity": ai_analysis["severity"]
        })
        complaint_doc["resolution"]["auto_response"] = auto_response
    
    # Insert into database
    result = await db.complaints.insert_one(complaint_doc)
    complaint_doc["_id"] = str(result.inserted_id)
    
    # TODO: Send notification email/SMS
    # TODO: Trigger webhook for department assignment
    
    return ComplaintResponse(**complaint_doc)


@router.get("/", response_model=ComplaintListResponse)
async def list_complaints(
    page: int = 1,
    page_size: int = 20,
    status: Optional[str] = None,
    category: Optional[str] = None,
    severity: Optional[str] = None,
    user_id: Optional[str] = None,
    db = Depends(get_database)
):
    """
    List all complaints with filters and pagination
    
    - **page**: Page number (default: 1)
    - **page_size**: Items per page (default: 20, max: 100)
    - **status**: Filter by status
    - **category**: Filter by category
    - **severity**: Filter by severity
    - **user_id**: Filter by user
    """
    
    # Build query
    query = {}
    if status:
        query["status"] = status
    if category:
        query["category"] = category
    if severity:
        query["severity"] = severity
    if user_id:
        query["user_id"] = user_id
    
    # Pagination
    skip = (page - 1) * page_size
    limit = min(page_size, settings.MAX_PAGE_SIZE)
    
    # Get total count
    total = await db.complaints.count_documents(query)
    
    # Get complaints
    cursor = db.complaints.find(query).sort("created_at", -1).skip(skip).limit(limit)
    complaints = []
    
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        complaints.append(ComplaintResponse(**doc))
    
    return ComplaintListResponse(
        total=total,
        page=page,
        page_size=page_size,
        complaints=complaints
    )


@router.get("/{complaint_id}", response_model=ComplaintResponse)
async def get_complaint(
    complaint_id: str,
    db = Depends(get_database)
):
    """Get complaint by ID"""
    
    complaint = await db.complaints.find_one({"complaint_id": complaint_id})
    
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint {complaint_id} not found"
        )
    
    complaint["_id"] = str(complaint["_id"])
    return ComplaintResponse(**complaint)


@router.put("/{complaint_id}", response_model=ComplaintResponse)
async def update_complaint(
    complaint_id: str,
    update_data: ComplaintUpdate,
    db = Depends(get_database)
):
    """Update complaint"""
    
    # Get existing complaint
    complaint = await db.complaints.find_one({"complaint_id": complaint_id})
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint {complaint_id} not found"
        )
    
    # Build update document
    update_doc = {"updated_at": datetime.utcnow()}
    
    if update_data.title:
        update_doc["title"] = update_data.title
    if update_data.description:
        update_doc["description"] = update_data.description
    if update_data.status:
        update_doc["status"] = update_data.status
        
        # Mark as resolved if status is Resolved
        if update_data.status == "Resolved" and not complaint.get("resolution", {}).get("resolved_at"):
            update_doc["resolution.resolved_at"] = datetime.utcnow()
    
    if update_data.resolution_note:
        update_doc["resolution.resolution_note"] = update_data.resolution_note
    
    # Update in database
    await db.complaints.update_one(
        {"complaint_id": complaint_id},
        {"$set": update_doc}
    )
    
    # Get updated complaint
    updated_complaint = await db.complaints.find_one({"complaint_id": complaint_id})
    updated_complaint["_id"] = str(updated_complaint["_id"])
    
    return ComplaintResponse(**updated_complaint)


@router.delete("/{complaint_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_complaint(
    complaint_id: str,
    db = Depends(get_database)
):
    """Delete complaint"""
    
    result = await db.complaints.delete_one({"complaint_id": complaint_id})
    
    if result.deleted_count == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint {complaint_id} not found"
        )
    
    return None


@router.get("/{complaint_id}/track", response_model=ComplaintTrackingResponse)
async def track_complaint(
    complaint_id: str,
    db = Depends(get_database)
):
    """Track complaint status and progress"""
    
    complaint = await db.complaints.find_one({"complaint_id": complaint_id})
    
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint {complaint_id} not found"
        )
    
    # Calculate progress
    status_progress = {
        "Submitted": 20,
        "Under Review": 40,
        "In Progress": 70,
        "Resolved": 100,
        "Closed": 100,
        "Rejected": 0
    }
    
    progress = status_progress.get(complaint["status"], 0)
    
    # Build timeline
    timeline = [
        {
            "stage": "Submitted",
            "date": complaint["created_at"].isoformat(),
            "completed": True
        }
    ]
    
    if complaint.get("resolution", {}).get("assigned_at"):
        timeline.append({
            "stage": "Under Review",
            "date": complaint["resolution"]["assigned_at"].isoformat(),
            "completed": True
        })
    
    if complaint["status"] in ["In Progress", "Resolved", "Closed"]:
        timeline.append({
            "stage": "In Progress",
            "date": complaint["updated_at"].isoformat(),
            "completed": True
        })
    
    if complaint.get("resolution", {}).get("resolved_at"):
        timeline.append({
            "stage": "Resolved",
            "date": complaint["resolution"]["resolved_at"].isoformat(),
            "completed": True
        })
    
    # Build updates
    updates = [
        {
            "message": "Complaint submitted successfully",
            "timestamp": complaint["created_at"].isoformat()
        }
    ]
    
    if complaint.get("ai_analysis", {}).get("auto_generated_response"):
        updates.append({
            "message": "Auto-response generated",
            "timestamp": complaint["created_at"].isoformat()
        })
    
    return ComplaintTrackingResponse(
        complaint_id=complaint_id,
        status=complaint["status"],
        current_stage=complaint["status"],
        progress_percentage=progress,
        timeline=timeline,
        estimated_resolution=complaint.get("ai_analysis", {}).get("estimated_resolution_time"),
        updates=updates
    )


@router.post("/voice", status_code=status.HTTP_201_CREATED)
async def create_voice_complaint(
    audio_file: UploadFile = File(...),
    location: Optional[str] = Form(None),
    db = Depends(get_database)
):
    """
    Submit complaint via voice recording
    
    - **audio_file**: Audio file (WAV, MP3)
    - **location**: Optional location JSON string
    """
    
    # TODO: Implement speech-to-text conversion
    # For now, return placeholder
    
    return {
        "success": True,
        "message": "Voice complaint received. Speech-to-text processing in progress.",
        "complaint_id": generate_complaint_id()
    }


@router.post("/image", status_code=status.HTTP_201_CREATED)
async def create_image_complaint(
    image_file: UploadFile = File(...),
    additional_info: Optional[str] = Form(None),
    location: Optional[str] = Form(None),
    db = Depends(get_database)
):
    """
    Submit complaint via image
    
    - **image_file**: Image file (JPG, PNG)
    - **additional_info**: Additional text information
    - **location**: Optional location JSON string
    """
    
    # TODO: Implement image OCR and analysis
    # For now, return placeholder
    
    return {
        "success": True,
        "message": "Image complaint received. Processing in progress.",
        "complaint_id": generate_complaint_id()
    }
