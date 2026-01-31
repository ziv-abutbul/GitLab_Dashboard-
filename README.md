# GitLab Analytics Dashboard - Complete Project

A professional, self-hosted GitLab analytics dashboard with real-time metrics, caching, and modern UI.

![Version](https://img.shields.io/badge/version-1.0.0-blue)
![Python](https://img.shields.io/badge/python-3.11+-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## 📋 Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [Deployment](#deployment)
- [API Documentation](#api-documentation)
- [Troubleshooting](#troubleshooting)

---

## ✨ Features

### Backend
- ✅ **Real GitLab Metrics** - Live data from your GitLab instance
- ✅ **Redis Caching** - 15-minute TTL for fast responses
- ✅ **Parallel Fetching** - 10 concurrent workers
- ✅ **Comprehensive APIs** - 7 detailed metric endpoints
- ✅ **Trend Calculations** - Automatic period comparisons
- ✅ **Production Ready** - Docker + OpenShift deployment

### Frontend
- ✅ **Modern UI** - Vue.js 3 with dark theme
- ✅ **Interactive Charts** - Chart.js visualizations
- ✅ **Real-time Updates** - Auto-refresh every 5 minutes
- ✅ **Responsive Design** - Works on all screen sizes
- ✅ **Smooth Animations** - Professional transitions

### Metrics
- 📊 Merge Requests (opened, merged, closed, approval rate)
- 📝 Commits (total, per-day average, hourly distribution)
- ✓ Pipelines (success rate, failures, duration)
- 🎯 Issues (opened, closed, resolution time)
- 👥 Contributors (top contributors, activity distribution)
- 🏆 Projects (most active, per-project breakdown)

---

## 🚀 Quick Start

### Using Docker Compose (Recommended)

```bash
# 1. Clone/Download the project
cd gitlab-dashboard

# 2. Configure environment
cp .env.example .env
nano .env  # Edit with your GitLab details

# 3. Start everything
docker-compose up -d

# 4. Open browser
http://localhost:5000
```

That's it! The dashboard should now be running.

---

## 📋 Prerequisites

### Required
- **GitLab** - Self-hosted instance (v16.0+)
- **Personal Access Token** - With `read_api` scope
- **Docker** - Version 24.0+ (for containerized deployment)
- **Python** - 3.11+ (for local development)

### Optional
- **Redis** - 7.0+ (included in Docker Compose)
- **OpenShift** - 4.12+ (for production deployment)

---

## 💻 Installation

### Option 1: Docker Compose (Production-like)

```bash
# Ensure Docker and Docker Compose are installed
docker --version
docker-compose --version

# Navigate to project
cd gitlab-dashboard

# Configure
cp .env.example .env
```

Edit `.env`:
```bash
GITLAB_URL=https://your-gitlab-instance.com
GITLAB_TOKEN=glpat-your-token-here
GITLAB_GROUP_ID=your-group-name-or-id
```

```bash
# Start services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start Redis (in separate terminal)
redis-server
# OR: docker run -d -p 6379:6379 redis:7-alpine

# Configure
cp .env.example .env
# Edit .env with your GitLab details

# Run application
python wsgi.py
```

---

## ⚙️ Configuration

### Environment Variables

Create a `.env` file from `.env.example`:

```bash
# GitLab Configuration (REQUIRED)
GITLAB_URL=https://gitlab.internal.company
GITLAB_TOKEN=glpat-xxxxxxxxxxxxxxxxxxxx
GITLAB_GROUP_ID=engineering

# Redis Configuration
REDIS_URL=redis://localhost:6379/0
REDIS_ENABLED=true
CACHE_TTL_MINUTES=15

# Application Configuration
FLASK_ENV=production
LOG_LEVEL=INFO
PORT=5000
```

### Getting Your GitLab Token

1. Go to GitLab → User Settings → Access Tokens
2. Create new token with scopes:
   - `read_api`
   - `read_repository`
3. Copy the token to your `.env` file

### Finding Your Group ID

**Method 1: From GitLab UI**
- Navigate to your group
- Settings → General
- Copy the Group ID

**Method 2: From API**
```bash
curl --header "PRIVATE-TOKEN: your_token" \
  "https://your-gitlab.com/api/v4/groups?search=your-group-name"
```

---

## 🎯 Running the Application

### Using Docker Compose

```bash
# Start (detached mode)
docker-compose up -d

# Start (with logs)
docker-compose up

# View logs
docker-compose logs -f dashboard

# Restart
docker-compose restart

# Stop
docker-compose stop

# Remove everything
docker-compose down -v
```

### Using Python Directly

```bash
# Activate virtual environment
source venv/bin/activate

# Run development server
python wsgi.py

# OR run with Gunicorn (production)
gunicorn --bind 0.0.0.0:5000 --workers 4 wsgi:application
```

### Access the Dashboard

Open your browser and navigate to:
```
http://localhost:5000
```

You should see the GitLab Analytics Dashboard with real data from your GitLab instance!

---

## 🌐 Deployment

### Docker Build

```bash
# Build image
docker build -t gitlab-dashboard:1.0.0 .

# Tag for your registry
docker tag gitlab-dashboard:1.0.0 your-registry.com/gitlab-dashboard:1.0.0

# Push to registry
docker push your-registry.com/gitlab-dashboard:1.0.0
```

### OpenShift Deployment

```bash
# 1. Create namespace
oc new-project devops-tools

# 2. Create ConfigMap and Secret
oc apply -f deployment/openshift/config-secret.yaml

# Edit the secret with your actual GitLab token:
oc edit secret gitlab-dashboard-secret

# 3. Deploy Redis
oc apply -f deployment/openshift/redis.yaml

# 4. Deploy Application
oc apply -f deployment/openshift/deployment.yaml
oc apply -f deployment/openshift/service-route.yaml

# 5. Check status
oc get pods -n devops-tools
oc get route -n devops-tools

# 6. View logs
oc logs -f deployment/gitlab-dashboard -n devops-tools
```

### Accessing on OpenShift

```bash
# Get the route URL
oc get route gitlab-dashboard -n devops-tools

# Example output:
# NAME               HOST/PORT                                    
# gitlab-dashboard   gitlab-dashboard.apps.openshift.company.com
```

Open the URL in your browser!

---

## 📚 API Documentation

### Base URL
```
http://localhost:5000/api/v1
```

### Endpoints

#### Get Overview Metrics
```bash
GET /api/v1/metrics/overview?period=7d

# Parameters:
# - period: 24h, 7d, or 30d

# Response:
{
  "group_id": "engineering",
  "group_name": "Engineering Team",
  "period": "7d",
  "timestamp": "2026-01-30T10:00:00Z",
  "metrics": {
    "merge_requests": { ... },
    "commits": { ... },
    "pipelines": { ... },
    "issues": { ... },
    "contributors": { ... },
    "projects": { ... }
  }
}
```

#### Get Specific Metrics

```bash
# Merge Requests
GET /api/v1/metrics/merge-requests?period=7d

# Commits
GET /api/v1/metrics/commits?period=7d

# Pipelines
GET /api/v1/metrics/pipelines?period=7d

# Issues
GET /api/v1/metrics/issues?period=7d

# Contributors
GET /api/v1/metrics/contributors?period=7d

# Projects
GET /api/v1/metrics/projects?period=7d
```

#### Cache Management

```bash
# Clear cache
POST /api/v1/cache/clear
```

#### Health Checks

```bash
# Basic health
GET /health

# Readiness (includes GitLab and Redis)
GET /ready

# Test GitLab connection
GET /api/v1/gitlab/test
```

---

## 🐛 Troubleshooting

### Dashboard Not Loading

**Check if services are running:**
```bash
docker-compose ps

# Should show:
# NAME          STATE    PORTS
# dashboard     Up       0.0.0.0:5000->5000/tcp
# redis         Up       6379/tcp
```

**Check logs:**
```bash
docker-compose logs -f dashboard
docker-compose logs -f redis
```

### "Cannot connect to GitLab" Error

**Verify GitLab URL is accessible:**
```bash
curl https://your-gitlab-instance.com
```

**Test GitLab token:**
```bash
curl --header "PRIVATE-TOKEN: your_token" \
  https://your-gitlab.com/api/v4/user
```

**Check environment variables:**
```bash
docker-compose exec dashboard env | grep GITLAB
```

### No Data Showing

**Verify group ID is correct:**
```bash
curl "http://localhost:5000/api/v1/gitlab/test"
```

**Try different time periods:**
- Maybe there's no activity in last 24h, try 7d or 30d

**Check logs for errors:**
```bash
docker-compose logs -f dashboard | grep ERROR
```

### Slow Performance

**Check cache is working:**
```bash
curl http://localhost:5000/ready

# Should show: "cache_available": true
```

**Test cache hit:**
```bash
# First request (slow - cache miss)
time curl "http://localhost:5000/api/v1/metrics/overview?period=7d"

# Second request (fast - cache hit)
time curl "http://localhost:5000/api/v1/metrics/overview?period=7d"
```

**Clear cache if needed:**
```bash
curl -X POST http://localhost:5000/api/v1/cache/clear
```

### Redis Not Working

**Check Redis is running:**
```bash
docker-compose ps redis

# Test Redis
docker-compose exec redis redis-cli ping
# Should return: PONG
```

**Check Redis keys:**
```bash
docker-compose exec redis redis-cli KEYS "metrics*"
```

### Port Already in Use

```bash
# Find process using port 5000
lsof -i :5000

# Kill the process
kill -9 <PID>

# OR change port in .env
PORT=8080
```

---

## 📊 Performance Metrics

### Expected Response Times

| Scenario | Response Time | Notes |
|----------|---------------|-------|
| Cache Hit | 10-50ms | Instant from Redis |
| Cache Miss (5 projects) | 1-2s | Parallel fetch |
| Cache Miss (20 projects) | 2-4s | Parallel fetch |
| Cache Miss (50 projects) | 4-8s | Parallel fetch |

### Resource Usage

- **Memory**: ~200-300MB (app + Redis)
- **CPU**: <5% idle, 20-50% during cache miss
- **Disk**: ~100MB (Docker images), ~50MB (Redis data)

---

## 🔧 Advanced Configuration

### Increase Cache TTL

```bash
# In .env
CACHE_TTL_MINUTES=30  # Instead of default 15
```

### Disable Cache (Development)

```bash
# In .env
REDIS_ENABLED=false
```

### Adjust Workers

```bash
# In .env
MAX_WORKERS=8  # Default is 4
```

### Change Log Level

```bash
# In .env
LOG_LEVEL=DEBUG  # Options: DEBUG, INFO, WARNING, ERROR
```

---

## 📁 Project Structure

```
gitlab-dashboard/
├── app/                       # Backend application
│   ├── api/                   # API endpoints
│   ├── services/              # Business logic
│   ├── models/                # Data models
│   └── utils/                 # Utilities
├── frontend/                  # Frontend application
│   ├── static/                # CSS, JS, images
│   └── templates/             # HTML templates
├── deployment/                # Deployment configs
│   ├── docker/                # Docker files
│   └── openshift/             # OpenShift manifests
├── docker-compose.yml         # Local development
├── Dockerfile                 # Production image
├── requirements.txt           # Python dependencies
├── wsgi.py                    # Application entry point
└── README.md                  # This file
```

---

## 🤝 Support

### Common Issues

1. **GitLab Connection Failed**
   - Check GITLAB_URL and GITLAB_TOKEN
   - Verify network connectivity
   - Ensure token has correct scopes

2. **No Metrics Displayed**
   - Verify GITLAB_GROUP_ID is correct
   - Check if group has recent activity
   - Try different time periods (24h/7d/30d)

3. **Cache Not Working**
   - Ensure Redis is running
   - Check REDIS_URL is correct
   - Verify REDIS_ENABLED=true

### Getting Help

- Check logs: `docker-compose logs -f`
- Test endpoints: `./test_endpoints.sh`
- Verify health: `curl http://localhost:5000/ready`

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🎉 Success!

If you see the dashboard with real data from your GitLab instance, congratulations! 🎊

The dashboard will:
- Auto-refresh every 5 minutes
- Cache data for 15 minutes
- Show metrics for your selected time period (24h/7d/30d)
- Display charts, tables, and trend indicators

**Enjoy your GitLab Analytics Dashboard!**
