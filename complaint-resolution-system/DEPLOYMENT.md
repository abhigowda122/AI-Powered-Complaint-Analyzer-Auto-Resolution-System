# 🚀 Deployment Guide

## Quick Start (Development)

### Prerequisites
- Python 3.9+
- Node.js 16+
- MongoDB 6.0+
- Docker & Docker Compose (optional)

### Method 1: Local Setup

#### 1. Start MongoDB
```bash
# Using Docker
docker run -d -p 27017:27017 --name mongodb mongo:6.0

# OR install MongoDB locally
# https://www.mongodb.com/docs/manual/installation/
```

#### 2. Backend Setup
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download ML models
python -m spacy download en_core_web_sm

# Setup environment
cp .env.example .env
# Edit .env with your configurations

# Start backend
uvicorn main:app --reload --port 8000
```

Backend will run at: http://localhost:8000

API Documentation: http://localhost:8000/docs

#### 3. Frontend Setup
```bash
cd frontend

# Install dependencies
npm install

# Setup environment
echo "REACT_APP_API_URL=http://localhost:8000/api/v1" > .env

# Start frontend
npm start
```

Frontend will run at: http://localhost:3000

### Method 2: Docker Setup (Recommended)

```bash
# Clone repository
git clone <repository-url>
cd complaint-resolution-system

# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Services:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- MongoDB: localhost:27017
- Redis: localhost:6379

## Production Deployment

### Option 1: AWS Deployment

#### 1. EC2 Setup
```bash
# Launch EC2 instance (t2.medium or higher)
# Amazon Linux 2 or Ubuntu 20.04

# Install Docker
sudo yum update -y
sudo yum install docker -y
sudo service docker start
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Clone and deploy
git clone <repository-url>
cd complaint-resolution-system
docker-compose up -d
```

#### 2. Configure Security Groups
- Port 80: HTTP
- Port 443: HTTPS
- Port 8000: API (if public)
- Port 3000: Frontend (if direct access)

#### 3. Setup Domain & SSL
```bash
# Install Nginx
sudo yum install nginx -y

# Configure reverse proxy
sudo nano /etc/nginx/conf.d/complaint-system.conf
```

Nginx configuration:
```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:3000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### 4. SSL with Certbot
```bash
sudo yum install certbot python3-certbot-nginx -y
sudo certbot --nginx -d yourdomain.com
```

### Option 2: Google Cloud Platform

#### 1. Cloud Run Deployment
```bash
# Build and push backend
gcloud builds submit --tag gcr.io/PROJECT_ID/complaint-backend ./backend
gcloud run deploy complaint-backend \
  --image gcr.io/PROJECT_ID/complaint-backend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated

# Build and push frontend
gcloud builds submit --tag gcr.io/PROJECT_ID/complaint-frontend ./frontend
gcloud run deploy complaint-frontend \
  --image gcr.io/PROJECT_ID/complaint-frontend \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated
```

#### 2. MongoDB Atlas
```bash
# Use MongoDB Atlas for production database
# https://www.mongodb.com/cloud/atlas

# Update backend .env
MONGODB_URL=mongodb+srv://username:password@cluster.mongodb.net/dbname
```

### Option 3: Heroku Deployment

#### Backend
```bash
cd backend

# Create Procfile
echo "web: uvicorn main:app --host 0.0.0.0 --port \$PORT" > Procfile

# Deploy
heroku create complaint-backend
heroku addons:create mongolab:sandbox
git push heroku main
```

#### Frontend
```bash
cd frontend

# Create static.json
echo '{"root": "build/", "clean_urls": false, "routes": {"/**": "index.html"}}' > static.json

# Deploy
heroku create complaint-frontend
heroku buildpacks:set mars/create-react-app
git push heroku main
```

### Option 4: Azure Deployment

```bash
# Create App Service
az webapp create --resource-group myResourceGroup \
  --plan myAppServicePlan \
  --name complaint-backend \
  --runtime "PYTHON|3.9"

# Deploy
az webapp up --name complaint-backend
```

## Environment Variables

### Backend (.env)
```env
MONGODB_URL=mongodb://production-url:27017
SECRET_KEY=production-secret-key-at-least-32-chars
DEBUG=False
ALLOWED_ORIGINS=["https://yourdomain.com"]
OPENAI_API_KEY=sk-your-production-key
```

### Frontend (.env)
```env
REACT_APP_API_URL=https://api.yourdomain.com/api/v1
```

## Database Indexes (Production)

```javascript
// MongoDB shell
use complaint_resolution_db

// Create indexes for performance
db.complaints.createIndex({ "complaint_id": 1 }, { unique: true })
db.complaints.createIndex({ "user_id": 1 })
db.complaints.createIndex({ "status": 1 })
db.complaints.createIndex({ "category": 1 })
db.complaints.createIndex({ "created_at": -1 })
db.complaints.createIndex({ "department": 1 })

db.users.createIndex({ "email": 1 }, { unique: true })
```

## Monitoring & Logging

### Setup Sentry (Error Tracking)
```bash
pip install sentry-sdk

# In backend/main.py
import sentry_sdk
sentry_sdk.init(dsn="your-sentry-dsn")
```

### Setup CloudWatch (AWS)
```bash
# Install CloudWatch agent
# Configure logs to stream to CloudWatch
```

## Backup Strategy

### MongoDB Backup
```bash
# Daily backup script
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
mongodump --uri="mongodb://localhost:27017/complaint_resolution_db" \
  --out="/backups/mongodb_$DATE"

# Compress
tar -czf "/backups/mongodb_$DATE.tar.gz" "/backups/mongodb_$DATE"

# Upload to S3
aws s3 cp "/backups/mongodb_$DATE.tar.gz" s3://your-backup-bucket/
```

### Automated Backups
```bash
# Add to crontab
0 2 * * * /path/to/backup-script.sh
```

## Performance Optimization

### 1. Enable Redis Caching
```python
# In backend
REDIS_URL=redis://production-redis:6379/0
CACHE_EXPIRE_SECONDS=3600
```

### 2. CDN for Static Assets
```bash
# Use CloudFront, Cloudflare, or similar
# Update frontend to use CDN URLs
```

### 3. Database Connection Pooling
```python
# In mongodb.py
mongodb_client = AsyncIOMotorClient(
    settings.MONGODB_URL,
    maxPoolSize=50,
    minPoolSize=10
)
```

## Security Checklist

- [ ] Change SECRET_KEY to strong random string
- [ ] Enable HTTPS with valid SSL certificate
- [ ] Set DEBUG=False in production
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Setup firewall rules
- [ ] Regular security updates
- [ ] Database authentication enabled
- [ ] Backup encryption enabled

## Scaling Considerations

### Horizontal Scaling
```bash
# Use load balancer (AWS ELB, Nginx)
# Deploy multiple backend instances
# Use Redis for session management
```

### Database Scaling
```bash
# MongoDB replica set for high availability
# Read replicas for heavy read workloads
# Sharding for very large datasets
```

## Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Expected response
{"success": true, "status": "healthy"}
```

## Troubleshooting

### Backend not starting
```bash
# Check logs
docker-compose logs backend

# Common issues:
# - MongoDB connection failed: Check MONGODB_URL
# - Port already in use: Change port or stop conflicting service
# - Missing dependencies: pip install -r requirements.txt
```

### Frontend not loading
```bash
# Check API connection
# Verify REACT_APP_API_URL in .env
# Check CORS configuration in backend
```

## Support

For deployment issues:
- Check documentation: /docs
- View logs: docker-compose logs
- GitHub Issues: <repository-url>/issues
- Email: support@example.com

---

**🎉 Congratulations! Your AI Complaint Resolution System is now deployed!**
