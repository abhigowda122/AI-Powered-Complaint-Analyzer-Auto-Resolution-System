# 🚀 Quick Start Guide

## Get Started in 5 Minutes!

### Step 1: Prerequisites

Make sure you have:
- ✅ Python 3.9+ installed
- ✅ Node.js 16+ installed
- ✅ MongoDB installed (or use Docker)

### Step 2: Clone & Setup

```bash
# Extract the ZIP file
unzip complaint-resolution-system.zip
cd complaint-resolution-system
```

### Step 3: Start MongoDB

**Option A: Using Docker (Easiest)**
```bash
docker run -d -p 27017:27017 --name mongodb mongo:6.0
```

**Option B: Local MongoDB**
```bash
# Start your local MongoDB service
# Windows: net start MongoDB
# Mac: brew services start mongodb-community
# Linux: sudo systemctl start mongod
```

### Step 4: Start Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies (takes 2-3 minutes)
pip install -r requirements.txt

# Download NLP model
python -m spacy download en_core_web_sm

# Copy environment file
cp .env.example .env

# Start backend (http://localhost:8000)
uvicorn main:app --reload
```

**✅ Backend is ready!** Open http://localhost:8000/docs to see API documentation

### Step 5: Start Frontend (New Terminal)

```bash
cd frontend

# Install dependencies (takes 2-3 minutes)
npm install

# Start frontend (http://localhost:3000)
npm start
```

**✅ Frontend is ready!** Browser will open automatically at http://localhost:3000

### Step 6: Test the System

1. **Open Browser**: http://localhost:3000
2. **Register Account**: Click "Get Started"
3. **Submit Complaint**: Click "Submit Complaint"
   - Example: "Power outage in my area for 3 hours, urgent fix needed"
4. **Watch AI Magic**: System will automatically:
   - 🤖 Classify category: "Electricity"
   - 😠 Detect sentiment: "Urgent"
   - ⚠️ Determine severity: "High"
   - 🎯 Route to: "Electrical Department"
   - 📧 Generate auto-response

---

## 🐳 Even Faster: Docker Method

If you have Docker installed:

```bash
# Start everything with one command
docker-compose up -d

# Wait 30 seconds for services to start

# Access:
# Frontend: http://localhost:3000
# Backend: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

That's it! 🎉

---

## 📝 Test Data Examples

### Good Test Complaints:

1. **Electricity Issue**
   - Title: "Frequent power cuts in residential area"
   - Description: "We are experiencing power outages 3-4 times daily for the past week. This is affecting work from home and online classes."

2. **Water Supply Problem**
   - Title: "No water supply for 2 days"
   - Description: "There has been no water supply in our apartment for the last 48 hours. We have reported this multiple times but no action taken."

3. **Delivery Issue**
   - Title: "Package not delivered but marked as delivered"
   - Description: "My order #12345 was marked delivered on Dec 10 but I never received it. The tracking shows delivered but package is missing."

4. **Product Defect**
   - Title: "Received damaged product"
   - Description: "The smartphone I ordered arrived with a cracked screen. Box was also damaged. Need replacement urgently."

### AI Will Detect:
- ✅ Category (15 types)
- ✅ Sentiment (Positive/Negative/Neutral/Urgent)
- ✅ Severity (Low/Medium/High/Critical)
- ✅ Auto-route to correct department
- ✅ Generate response template

---

## 🎯 What to Check

### 1. Backend API Endpoints
Visit http://localhost:8000/docs to see:
- POST /api/v1/complaints/ - Submit complaint
- GET /api/v1/complaints/ - List complaints
- GET /api/v1/analytics/dashboard - Dashboard metrics
- GET /api/v1/analytics/trends - Complaint trends

### 2. Test API Directly
```bash
# Submit test complaint via API
curl -X POST "http://localhost:8000/api/v1/complaints/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Test complaint",
    "description": "This is a test complaint for electricity issue. Power is out.",
    "input_type": "text"
  }'
```

### 3. Check Database
```bash
# Connect to MongoDB
mongo

# List databases
show dbs

# Use complaint database
use complaint_resolution_db

# Count complaints
db.complaints.count()

# View complaints
db.complaints.find().pretty()
```

---

## ❗ Troubleshooting

### Backend won't start
```bash
# Check MongoDB is running
mongo --eval "db.version()"

# If error, start MongoDB
docker run -d -p 27017:27017 mongo:6.0

# Check port 8000 is free
lsof -i :8000  # Mac/Linux
netstat -ano | findstr :8000  # Windows
```

### Frontend won't start
```bash
# Delete node_modules and reinstall
rm -rf node_modules
npm install

# Check port 3000 is free
lsof -i :3000  # Mac/Linux
netstat -ano | findstr :3000  # Windows
```

### ML Models not loading
```bash
# Download transformers models manually
python -c "from transformers import pipeline; pipeline('sentiment-analysis')"
```

---

## 📚 Next Steps

1. **Explore Features**:
   - Submit complaints via voice (coming soon)
   - Upload images with complaints
   - Track complaint status
   - View analytics dashboard

2. **Customize**:
   - Add more categories in `backend/app/core/config.py`
   - Modify ML models in `backend/app/services/ml_service.py`
   - Customize UI in `frontend/src/`

3. **Deploy**:
   - See `DEPLOYMENT.md` for production deployment
   - Options: AWS, GCP, Azure, Heroku

4. **Train Custom Models**:
   - See `ml_engine/train_classifier.py`
   - Prepare your dataset
   - Train on your data

---

## 🎓 For Academic Projects

### What to Showcase:

1. **AI/ML Components**:
   - BERT-based text classification
   - Sentiment analysis with RoBERTa
   - Fake complaint detection
   - Auto-response generation

2. **Full-Stack Skills**:
   - FastAPI backend with async operations
   - React frontend with modern UI
   - MongoDB database
   - Docker containerization

3. **Real-World Features**:
   - Multi-format input (text/voice/image)
   - Analytics dashboard
   - Auto-routing to departments
   - Real-time tracking

4. **Advanced Concepts**:
   - NLP and transformers
   - REST API design
   - Microservices architecture
   - CI/CD ready

### Demo Tips:

1. Show live complaint submission
2. Highlight AI classification in real-time
3. Demonstrate analytics dashboard
4. Explain the ML pipeline
5. Show API documentation

---

## 🤝 Need Help?

- **Documentation**: See README.md for detailed info
- **API Docs**: http://localhost:8000/docs
- **Deployment**: See DEPLOYMENT.md
- **ML Training**: See ml_engine/ folder

---

**🎉 Enjoy your AI-Powered Complaint Resolution System!**

Built with ❤️ for students, developers, and innovators.
