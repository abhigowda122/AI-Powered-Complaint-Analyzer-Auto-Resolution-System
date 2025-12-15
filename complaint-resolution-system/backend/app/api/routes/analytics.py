"""
Analytics API Routes
"""

from fastapi import APIRouter, Depends, Query
from typing import Optional, Dict, List
from datetime import datetime, timedelta
from collections import defaultdict

from app.database.mongodb import get_database

router = APIRouter()


@router.get("/dashboard")
async def get_dashboard_metrics(
    days: int = Query(default=30, description="Number of days for metrics"),
    db = Depends(get_database)
):
    """
    Get dashboard metrics and statistics
    
    - **days**: Number of days to analyze (default: 30)
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Total complaints
    total_complaints = await db.complaints.count_documents({
        "created_at": {"$gte": start_date}
    })
    
    # New complaints (last 24 hours)
    yesterday = datetime.utcnow() - timedelta(days=1)
    new_complaints = await db.complaints.count_documents({
        "created_at": {"$gte": yesterday}
    })
    
    # Resolved complaints
    resolved_complaints = await db.complaints.count_documents({
        "status": "Resolved",
        "created_at": {"$gte": start_date}
    })
    
    # In progress
    in_progress = await db.complaints.count_documents({
        "status": "In Progress",
        "created_at": {"$gte": start_date}
    })
    
    # Resolution rate
    resolution_rate = (resolved_complaints / total_complaints * 100) if total_complaints > 0 else 0
    
    # Average resolution time
    resolved_cursor = db.complaints.find({
        "status": "Resolved",
        "resolution.resolved_at": {"$exists": True},
        "created_at": {"$gte": start_date}
    })
    
    resolution_times = []
    async for complaint in resolved_cursor:
        if complaint.get("resolution", {}).get("resolved_at"):
            time_diff = (complaint["resolution"]["resolved_at"] - complaint["created_at"]).total_seconds()
            resolution_times.append(time_diff / 3600)  # Convert to hours
    
    avg_resolution_time = sum(resolution_times) / len(resolution_times) if resolution_times else 0
    
    # By status
    status_pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {"$group": {"_id": "$status", "count": {"$sum": 1}}}
    ]
    status_cursor = db.complaints.aggregate(status_pipeline)
    by_status = {}
    async for doc in status_cursor:
        by_status[doc["_id"]] = doc["count"]
    
    # By severity
    severity_pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {"$group": {"_id": "$severity", "count": {"$sum": 1}}}
    ]
    severity_cursor = db.complaints.aggregate(severity_pipeline)
    by_severity = {}
    async for doc in severity_cursor:
        by_severity[doc["_id"]] = doc["count"]
    
    # By category
    category_pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {"$group": {"_id": "$category", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 10}
    ]
    category_cursor = db.complaints.aggregate(category_pipeline)
    by_category = {}
    async for doc in category_cursor:
        by_category[doc["_id"]] = doc["count"]
    
    # Sentiment distribution
    sentiment_pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {"$group": {"_id": "$sentiment", "count": {"$sum": 1}}}
    ]
    sentiment_cursor = db.complaints.aggregate(sentiment_pipeline)
    by_sentiment = {}
    async for doc in sentiment_cursor:
        by_sentiment[doc["_id"]] = doc["count"]
    
    return {
        "success": True,
        "data": {
            "overview": {
                "total_complaints": total_complaints,
                "new_complaints_24h": new_complaints,
                "resolved_complaints": resolved_complaints,
                "in_progress": in_progress,
                "resolution_rate": round(resolution_rate, 2),
                "avg_resolution_time_hours": round(avg_resolution_time, 2)
            },
            "by_status": by_status,
            "by_severity": by_severity,
            "by_category": by_category,
            "by_sentiment": by_sentiment
        }
    }


@router.get("/trends")
async def get_complaint_trends(
    days: int = Query(default=30, description="Number of days"),
    db = Depends(get_database)
):
    """
    Get complaint trends over time
    
    - **days**: Number of days to analyze
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Daily complaint count
    pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {
            "$group": {
                "_id": {
                    "$dateToString": {
                        "format": "%Y-%m-%d",
                        "date": "$created_at"
                    }
                },
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"_id": 1}}
    ]
    
    cursor = db.complaints.aggregate(pipeline)
    daily_counts = []
    async for doc in cursor:
        daily_counts.append({
            "date": doc["_id"],
            "count": doc["count"]
        })
    
    # Category trends
    category_pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {
            "$group": {
                "_id": {
                    "date": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$created_at"
                        }
                    },
                    "category": "$category"
                },
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"_id.date": 1}}
    ]
    
    cursor = db.complaints.aggregate(category_pipeline)
    category_trends = defaultdict(list)
    async for doc in cursor:
        category_trends[doc["_id"]["category"]].append({
            "date": doc["_id"]["date"],
            "count": doc["count"]
        })
    
    return {
        "success": True,
        "data": {
            "daily_complaints": daily_counts,
            "category_trends": dict(category_trends)
        }
    }


@router.get("/categories")
async def get_category_analysis(
    days: int = Query(default=30, description="Number of days"),
    db = Depends(get_database)
):
    """
    Detailed category analysis
    
    - **days**: Number of days to analyze
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {
            "$group": {
                "_id": "$category",
                "count": {"$sum": 1},
                "resolved": {
                    "$sum": {"$cond": [{"$eq": ["$status", "Resolved"]}, 1, 0]}
                },
                "avg_severity_score": {
                    "$avg": {
                        "$switch": {
                            "branches": [
                                {"case": {"$eq": ["$severity", "Low"]}, "then": 1},
                                {"case": {"$eq": ["$severity", "Medium"]}, "then": 2},
                                {"case": {"$eq": ["$severity", "High"]}, "then": 3},
                                {"case": {"$eq": ["$severity", "Critical"]}, "then": 4}
                            ],
                            "default": 1
                        }
                    }
                }
            }
        },
        {"$sort": {"count": -1}}
    ]
    
    cursor = db.complaints.aggregate(pipeline)
    categories = []
    
    async for doc in cursor:
        resolution_rate = (doc["resolved"] / doc["count"] * 100) if doc["count"] > 0 else 0
        categories.append({
            "category": doc["_id"],
            "total_complaints": doc["count"],
            "resolved": doc["resolved"],
            "resolution_rate": round(resolution_rate, 2),
            "avg_severity": round(doc["avg_severity_score"], 2)
        })
    
    return {
        "success": True,
        "data": categories
    }


@router.get("/sentiment")
async def get_sentiment_analysis(
    days: int = Query(default=30, description="Number of days"),
    category: Optional[str] = Query(default=None, description="Filter by category"),
    db = Depends(get_database)
):
    """
    Sentiment analysis over time
    
    - **days**: Number of days to analyze
    - **category**: Optional category filter
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    match_query = {"created_at": {"$gte": start_date}}
    if category:
        match_query["category"] = category
    
    # Overall sentiment distribution
    sentiment_pipeline = [
        {"$match": match_query},
        {"$group": {"_id": "$sentiment", "count": {"$sum": 1}}}
    ]
    
    cursor = db.complaints.aggregate(sentiment_pipeline)
    sentiment_dist = {}
    async for doc in cursor:
        sentiment_dist[doc["_id"]] = doc["count"]
    
    # Sentiment trends
    trend_pipeline = [
        {"$match": match_query},
        {
            "$group": {
                "_id": {
                    "date": {
                        "$dateToString": {
                            "format": "%Y-%m-%d",
                            "date": "$created_at"
                        }
                    },
                    "sentiment": "$sentiment"
                },
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"_id.date": 1}}
    ]
    
    cursor = db.complaints.aggregate(trend_pipeline)
    sentiment_trends = defaultdict(list)
    async for doc in cursor:
        sentiment_trends[doc["_id"]["sentiment"]].append({
            "date": doc["_id"]["date"],
            "count": doc["count"]
        })
    
    return {
        "success": True,
        "data": {
            "distribution": sentiment_dist,
            "trends": dict(sentiment_trends)
        }
    }


@router.get("/departments")
async def get_department_performance(
    days: int = Query(default=30, description="Number of days"),
    db = Depends(get_database)
):
    """
    Department performance metrics
    
    - **days**: Number of days to analyze
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {
            "$group": {
                "_id": "$department",
                "total_complaints": {"$sum": 1},
                "resolved": {
                    "$sum": {"$cond": [{"$eq": ["$status", "Resolved"]}, 1, 0]}
                },
                "in_progress": {
                    "$sum": {"$cond": [{"$eq": ["$status", "In Progress"]}, 1, 0]}
                },
                "pending": {
                    "$sum": {"$cond": [
                        {"$in": ["$status", ["Submitted", "Under Review"]]}, 1, 0
                    ]}
                }
            }
        },
        {"$sort": {"total_complaints": -1}}
    ]
    
    cursor = db.complaints.aggregate(pipeline)
    departments = []
    
    async for doc in cursor:
        resolution_rate = (doc["resolved"] / doc["total_complaints"] * 100) if doc["total_complaints"] > 0 else 0
        departments.append({
            "department": doc["_id"],
            "total_complaints": doc["total_complaints"],
            "resolved": doc["resolved"],
            "in_progress": doc["in_progress"],
            "pending": doc["pending"],
            "resolution_rate": round(resolution_rate, 2)
        })
    
    return {
        "success": True,
        "data": departments
    }


@router.get("/heatmap")
async def get_location_heatmap(
    days: int = Query(default=30, description="Number of days"),
    db = Depends(get_database)
):
    """
    Get geographic distribution of complaints
    
    - **days**: Number of days to analyze
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # City-wise distribution
    pipeline = [
        {"$match": {
            "created_at": {"$gte": start_date},
            "location.city": {"$exists": True}
        }},
        {
            "$group": {
                "_id": {
                    "city": "$location.city",
                    "state": "$location.state"
                },
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}},
        {"$limit": 50}
    ]
    
    cursor = db.complaints.aggregate(pipeline)
    locations = []
    
    async for doc in cursor:
        locations.append({
            "city": doc["_id"]["city"],
            "state": doc["_id"]["state"],
            "count": doc["count"]
        })
    
    return {
        "success": True,
        "data": locations
    }


@router.get("/top-keywords")
async def get_top_keywords(
    days: int = Query(default=30, description="Number of days"),
    limit: int = Query(default=20, description="Number of keywords"),
    db = Depends(get_database)
):
    """
    Get most common keywords from complaints
    
    - **days**: Number of days to analyze
    - **limit**: Number of top keywords to return
    """
    
    start_date = datetime.utcnow() - timedelta(days=days)
    
    # Aggregate keywords
    pipeline = [
        {"$match": {"created_at": {"$gte": start_date}}},
        {"$unwind": "$ai_analysis.keywords"},
        {
            "$group": {
                "_id": "$ai_analysis.keywords",
                "count": {"$sum": 1}
            }
        },
        {"$sort": {"count": -1}},
        {"$limit": limit}
    ]
    
    cursor = db.complaints.aggregate(pipeline)
    keywords = []
    
    async for doc in cursor:
        keywords.append({
            "keyword": doc["_id"],
            "count": doc["count"]
        })
    
    return {
        "success": True,
        "data": keywords
    }
