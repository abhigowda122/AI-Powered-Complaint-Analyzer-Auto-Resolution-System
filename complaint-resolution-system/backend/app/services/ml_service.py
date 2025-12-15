"""
ML Service for Complaint Analysis
Handles classification, sentiment analysis, and AI processing
"""

import torch
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    pipeline
)
from typing import Dict, List, Optional, Tuple
import numpy as np
from datetime import datetime, timedelta
import re
from collections import Counter

from app.core.config import settings


class MLService:
    """Machine Learning Service for complaint processing"""
    
    def __init__(self):
        self.device = "cuda" if torch.cuda.is_available() and settings.DEVICE == "cuda" else "cpu"
        self.classifier_model = None
        self.classifier_tokenizer = None
        self.sentiment_pipeline = None
        self.categories = settings.COMPLAINT_CATEGORIES
        
    async def load_models(self):
        """Load all ML models"""
        print(f"🤖 Loading ML models on device: {self.device}")
        
        try:
            # Load sentiment analysis model
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                device=0 if self.device == "cuda" else -1
            )
            print("✅ Sentiment model loaded")
            
            # For classification, we'll use zero-shot classification
            self.classifier_pipeline = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli",
                device=0 if self.device == "cuda" else -1
            )
            print("✅ Classification model loaded")
            
        except Exception as e:
            print(f"⚠️ Error loading models: {e}")
            print("📝 Using fallback rule-based models")
            
    def classify_complaint(self, text: str) -> Dict:
        """
        Classify complaint into categories
        
        Args:
            text: Complaint text
            
        Returns:
            Dictionary with category and confidence
        """
        try:
            if self.classifier_pipeline:
                result = self.classifier_pipeline(
                    text,
                    candidate_labels=self.categories,
                    multi_label=False
                )
                return {
                    "category": result["labels"][0],
                    "confidence": result["scores"][0],
                    "all_scores": dict(zip(result["labels"], result["scores"]))
                }
        except Exception as e:
            print(f"Classification error: {e}")
        
        # Fallback: Rule-based classification
        return self._rule_based_classification(text)
    
    def _rule_based_classification(self, text: str) -> Dict:
        """Fallback rule-based classification"""
        text_lower = text.lower()
        
        # Keywords for each category
        keywords = {
            "Electricity": ["electricity", "power", "outage", "blackout", "voltage", "transformer", "meter"],
            "Water Supply": ["water", "supply", "tap", "pipeline", "drainage", "leak", "sewage"],
            "Road & Infrastructure": ["road", "pothole", "street", "pavement", "bridge", "infrastructure"],
            "Delivery Issue": ["delivery", "courier", "shipment", "package", "arrived", "delayed"],
            "Product Defect": ["defect", "damaged", "broken", "faulty", "quality", "manufacturing"],
            "Fraud & Scam": ["fraud", "scam", "fake", "cheat", "unauthorized", "suspicious"],
            "Payment Issue": ["payment", "transaction", "refund", "charge", "billing", "invoice"],
            "Service Delay": ["delay", "late", "slow", "waiting", "pending", "time"],
            "Customer Support": ["support", "help", "service", "response", "representative"],
            "Refund Request": ["refund", "return", "money back", "reimbursement"],
            "Quality Issue": ["quality", "poor", "substandard", "inferior"],
            "Safety Concern": ["safety", "danger", "risk", "hazard", "unsafe"],
            "Privacy Violation": ["privacy", "data", "personal", "information", "breach"],
            "Technical Issue": ["technical", "bug", "error", "crash", "not working"]
        }
        
        scores = {}
        for category, words in keywords.items():
            score = sum(1 for word in words if word in text_lower)
            scores[category] = score
        
        if max(scores.values()) > 0:
            best_category = max(scores, key=scores.get)
            confidence = min(scores[best_category] / 5, 1.0)
        else:
            best_category = "Other"
            confidence = 0.5
            
        return {
            "category": best_category,
            "confidence": confidence,
            "all_scores": scores
        }
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment of complaint
        
        Args:
            text: Complaint text
            
        Returns:
            Dictionary with sentiment and score
        """
        try:
            if self.sentiment_pipeline:
                result = self.sentiment_pipeline(text[:512])[0]
                
                # Map labels
                label_map = {
                    "negative": "Negative",
                    "neutral": "Neutral",
                    "positive": "Positive"
                }
                
                sentiment = label_map.get(result["label"].lower(), "Neutral")
                score = result["score"]
                
                # Check for urgent keywords
                if self._is_urgent(text):
                    sentiment = "Urgent"
                    score = 0.95
                
                return {
                    "sentiment": sentiment,
                    "score": score,
                    "confidence": score
                }
        except Exception as e:
            print(f"Sentiment analysis error: {e}")
        
        # Fallback: Rule-based sentiment
        return self._rule_based_sentiment(text)
    
    def _rule_based_sentiment(self, text: str) -> Dict:
        """Fallback rule-based sentiment analysis"""
        text_lower = text.lower()
        
        positive_words = ["good", "great", "excellent", "happy", "satisfied", "thank", "resolved"]
        negative_words = ["bad", "poor", "terrible", "angry", "disappointed", "frustrated", "worst"]
        urgent_words = ["urgent", "emergency", "immediately", "critical", "asap", "help"]
        
        if any(word in text_lower for word in urgent_words):
            return {"sentiment": "Urgent", "score": 0.95, "confidence": 0.85}
        
        pos_count = sum(1 for word in positive_words if word in text_lower)
        neg_count = sum(1 for word in negative_words if word in text_lower)
        
        if neg_count > pos_count:
            return {"sentiment": "Negative", "score": 0.7, "confidence": 0.7}
        elif pos_count > neg_count:
            return {"sentiment": "Positive", "score": 0.7, "confidence": 0.7}
        else:
            return {"sentiment": "Neutral", "score": 0.6, "confidence": 0.6}
    
    def _is_urgent(self, text: str) -> bool:
        """Check if complaint is urgent"""
        urgent_keywords = [
            "urgent", "emergency", "immediately", "asap", "critical",
            "danger", "life", "death", "fire", "accident", "injury"
        ]
        return any(keyword in text.lower() for keyword in urgent_keywords)
    
    def determine_severity(self, text: str, sentiment: str, category: str) -> str:
        """
        Determine severity level
        
        Args:
            text: Complaint text
            sentiment: Sentiment analysis result
            category: Complaint category
            
        Returns:
            Severity level
        """
        text_lower = text.lower()
        
        # Critical keywords
        critical_keywords = ["emergency", "danger", "life", "death", "critical", "fire", "accident"]
        if any(keyword in text_lower for keyword in critical_keywords):
            return "Critical"
        
        # Urgent sentiment
        if sentiment == "Urgent":
            return "High"
        
        # Category-based severity
        high_priority_categories = ["Safety Concern", "Fraud & Scam", "Privacy Violation"]
        if category in high_priority_categories:
            return "High"
        
        medium_priority_categories = ["Product Defect", "Service Delay", "Quality Issue"]
        if category in medium_priority_categories:
            return "Medium"
        
        return "Low"
    
    def detect_fake_complaint(self, text: str, user_history: Optional[List] = None) -> float:
        """
        Detect if complaint is potentially fake
        
        Args:
            text: Complaint text
            user_history: User's complaint history
            
        Returns:
            Probability of being fake (0-1)
        """
        fake_score = 0.0
        
        # Check for spam patterns
        if self._has_spam_patterns(text):
            fake_score += 0.3
        
        # Check text quality
        if len(text) < 20:
            fake_score += 0.2
        
        # Check for repeated complaints
        if user_history and len(user_history) > 10:
            fake_score += 0.2
        
        # Check for suspicious keywords
        suspicious = ["test", "testing", "fake", "spam", "asdfgh"]
        if any(word in text.lower() for word in suspicious):
            fake_score += 0.4
        
        return min(fake_score, 1.0)
    
    def _has_spam_patterns(self, text: str) -> bool:
        """Check for spam patterns"""
        # Excessive repetition
        words = text.lower().split()
        if len(words) > 5:
            word_freq = Counter(words)
            most_common_freq = word_freq.most_common(1)[0][1]
            if most_common_freq > len(words) * 0.5:
                return True
        
        # All caps
        if text.isupper() and len(text) > 20:
            return True
        
        # Excessive punctuation
        if text.count("!") > 5 or text.count("?") > 5:
            return True
        
        return False
    
    def extract_keywords(self, text: str, top_n: int = 5) -> List[str]:
        """Extract key phrases from text"""
        # Simple keyword extraction
        words = re.findall(r'\b[a-zA-Z]{4,}\b', text.lower())
        
        # Remove common words
        stop_words = {"this", "that", "with", "from", "have", "been", "were", "their", "there"}
        words = [w for w in words if w not in stop_words]
        
        # Get most common
        word_freq = Counter(words)
        return [word for word, _ in word_freq.most_common(top_n)]
    
    def generate_action_plan(self, category: str, severity: str) -> str:
        """Generate suggested action plan"""
        action_plans = {
            "Critical": "IMMEDIATE ACTION REQUIRED: Escalate to senior management. Assign dedicated team. Resolve within 2 hours.",
            "High": "High Priority: Assign to specialized team. Resolve within 24 hours. Send status updates every 4 hours.",
            "Medium": "Standard Priority: Assign to relevant department. Resolve within 3-5 business days.",
            "Low": "Normal Priority: Queue for processing. Resolve within 7 business days."
        }
        return action_plans.get(severity, "Review and process according to standard procedure.")
    
    def estimate_resolution_time(self, severity: str, category: str) -> str:
        """Estimate resolution time"""
        time_estimates = {
            "Critical": "2-4 hours",
            "High": "1-2 days",
            "Medium": "3-5 days",
            "Low": "5-7 days"
        }
        return time_estimates.get(severity, "5-7 days")
    
    def generate_auto_response(self, complaint_data: Dict) -> str:
        """Generate automated response"""
        category = complaint_data.get("category", "")
        severity = complaint_data.get("severity", "")
        complaint_id = complaint_data.get("complaint_id", "")
        
        response = f"""Dear Customer,

Thank you for bringing this matter to our attention.

Your complaint (ID: {complaint_id}) regarding {category} has been received and is being processed with {severity} priority.

Our team is reviewing your case and will take appropriate action. You will receive updates on the progress.

Expected resolution time: {self.estimate_resolution_time(severity, category)}

We apologize for any inconvenience caused and assure you of our best service.

Best regards,
Customer Support Team
Complaint Resolution System
"""
        return response
    
    async def process_complaint(self, text: str, user_history: Optional[List] = None) -> Dict:
        """
        Complete AI processing of complaint
        
        Args:
            text: Complaint text
            user_history: User's previous complaints
            
        Returns:
            Complete analysis results
        """
        # Classification
        classification = self.classify_complaint(text)
        
        # Sentiment analysis
        sentiment = self.analyze_sentiment(text)
        
        # Severity determination
        severity = self.determine_severity(
            text,
            sentiment["sentiment"],
            classification["category"]
        )
        
        # Fake detection
        fake_prob = self.detect_fake_complaint(text, user_history)
        
        # Keywords
        keywords = self.extract_keywords(text)
        
        # Action plan
        action_plan = self.generate_action_plan(classification["category"], severity)
        
        # Resolution time
        resolution_time = self.estimate_resolution_time(severity, classification["category"])
        
        return {
            "category": classification["category"],
            "category_confidence": classification["confidence"],
            "sentiment": sentiment["sentiment"],
            "sentiment_score": sentiment["score"],
            "severity": severity,
            "fake_probability": fake_prob,
            "keywords": keywords,
            "suggested_action": action_plan,
            "estimated_resolution_time": resolution_time,
            "is_likely_fake": fake_prob > settings.FAKE_DETECTION_THRESHOLD
        }


# Global instance
ml_service = MLService()
