"""
Complaint Data Models
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class ComplaintCategory(str, Enum):
    """Complaint categories"""
    ELECTRICITY = "Electricity"
    WATER = "Water Supply"
    ROAD = "Road & Infrastructure"
    DELIVERY = "Delivery Issue"
    PRODUCT_DEFECT = "Product Defect"
    FRAUD = "Fraud & Scam"
    PAYMENT = "Payment Issue"
    SERVICE_DELAY = "Service Delay"
    CUSTOMER_SUPPORT = "Customer Support"
    REFUND = "Refund Request"
    QUALITY = "Quality Issue"
    SAFETY = "Safety Concern"
    PRIVACY = "Privacy Violation"
    TECHNICAL = "Technical Issue"
    OTHER = "Other"


class SeverityLevel(str, Enum):
    """Severity levels"""
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    CRITICAL = "Critical"


class ComplaintStatus(str, Enum):
    """Complaint status"""
    SUBMITTED = "Submitted"
    UNDER_REVIEW = "Under Review"
    IN_PROGRESS = "In Progress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"
    REJECTED = "Rejected"


class SentimentType(str, Enum):
    """Sentiment types"""
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    NEUTRAL = "Neutral"
    URGENT = "Urgent"


class LocationModel(BaseModel):
    """Location information"""
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    pincode: Optional[str] = None
    coordinates: Optional[List[float]] = None  # [latitude, longitude]


class AIAnalysisModel(BaseModel):
    """AI analysis results"""
    category: str
    category_confidence: float
    sentiment: str
    sentiment_score: float
    severity: str
    fake_probability: float
    keywords: List[str] = []
    suggested_action: Optional[str] = None
    estimated_resolution_time: Optional[str] = None
    auto_generated_response: Optional[str] = None


class ResolutionModel(BaseModel):
    """Complaint resolution details"""
    assigned_to: Optional[str] = None
    assigned_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    resolution_note: Optional[str] = None
    auto_response: Optional[str] = None


class ComplaintBase(BaseModel):
    """Base complaint model"""
    title: str = Field(..., min_length=5, max_length=200)
    description: str = Field(..., min_length=10, max_length=5000)
    category: Optional[str] = None
    location: Optional[LocationModel] = None


class ComplaintCreate(ComplaintBase):
    """Create complaint request"""
    attachments: Optional[List[str]] = []
    input_type: str = "text"  # text, voice, image


class ComplaintUpdate(BaseModel):
    """Update complaint request"""
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[ComplaintStatus] = None
    resolution_note: Optional[str] = None


class VoiceComplaintCreate(BaseModel):
    """Voice complaint submission"""
    audio_file: str
    location: Optional[LocationModel] = None


class ImageComplaintCreate(BaseModel):
    """Image complaint submission"""
    image_file: str
    additional_info: Optional[str] = None
    location: Optional[LocationModel] = None


class ComplaintResponse(ComplaintBase):
    """Complaint response model"""
    id: str = Field(alias="_id")
    complaint_id: str
    user_id: str
    status: str
    severity: str
    sentiment: Optional[str] = None
    department: Optional[str] = None
    ai_analysis: Optional[AIAnalysisModel] = None
    resolution: Optional[ResolutionModel] = None
    attachments: List[str] = []
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ComplaintListResponse(BaseModel):
    """List of complaints"""
    total: int
    page: int
    page_size: int
    complaints: List[ComplaintResponse]


class ComplaintStatsResponse(BaseModel):
    """Complaint statistics"""
    total_complaints: int
    by_status: Dict[str, int]
    by_category: Dict[str, int]
    by_severity: Dict[str, int]
    by_sentiment: Dict[str, int]
    avg_resolution_time: Optional[float] = None
    resolution_rate: float


class ComplaintTrackingResponse(BaseModel):
    """Complaint tracking information"""
    complaint_id: str
    status: str
    current_stage: str
    progress_percentage: int
    timeline: List[Dict[str, Any]]
    estimated_resolution: Optional[str] = None
    updates: List[Dict[str, Any]]


class DepartmentAssignment(BaseModel):
    """Department assignment"""
    complaint_id: str
    department: str
    assigned_to: Optional[str] = None
    priority: Optional[str] = None
    notes: Optional[str] = None
