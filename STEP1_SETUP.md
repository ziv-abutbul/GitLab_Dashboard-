# Step 1 - Backend Foundation Setup

## What Was Built

✅ Complete backend folder structure  
✅ Flask application with app factory pattern  
✅ Configuration management via environment variables  
✅ GitLab API client with retry logic and pagination  
✅ Health check endpoints  
✅ Mock metrics endpoint  
✅ Structured JSON logging  
✅ Error handling  
✅ CORS and rate limiting  

---

## Folder Structure

```
gitlab-dashboard/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── config.py                # Configuration management
│   ├── extensions.py            # Flask extensions (CORS, rate limiter)
│   │
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py            # Main API endpoints
│   │   ├── health.py            # Health check endpoints
│   │   └── errors.py            # Error handlers
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   └── gitlab_client.py     # GitLab API client
│   │
│   ├── models/
│   │   └── __init__.py          # Placeholder (Step 2)
│   │
│   └── utils/
│       ├── __init__.py
│       ├── logger.py            # JSON logging
│       └── date_utils.py        # Date/time utilities
│
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
└── wsgi.py                      # WSGI entry point
```

---

## Setup Instructions

### 1. Prerequisites

- Python 3.11+
- GitLab instance with API access
- Personal Access Token with `read_api` scope

### 2. Installation

```bash
# Navigate to project directory
cd gitlab-dashboard

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy environment template
cp .env.example .env

# Edit .env with your values
nano .env  # or use your preferred editor
```

**Required configuration:**

```bash
GITLAB_URL=https://your-gitlab-instance.com
GITLAB_TOKEN=glpat-your-personal-access-token
GITLAB_GROUP_ID=your-group-name-or-id
```

**Finding your Group ID:**

Option 1: From GitLab UI
- Navigate to your group
- Settings → General
- Copy the Group ID

Option 2: From API
```bash
curl --header "PRIVATE-TOKEN: your_token" \
  "https://your-gitlab.com/api/v4/groups?search=your-group-name"
```

### 4. Run the Application

```bash
# Development mode
python wsgi.py

# Production mode with Gunicorn (if installed)
gunicorn --bind 0.0.0.0:5000 --workers 4 wsgi:application
```

---

## Testing the Endpoints

### 1. Health Check

```bash
curl http://localhost:5000/health
```

**Expected response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-30T10:30:00Z",
  "service": "gitlab-dashboard"
}
```

---

### 2. Readiness Check (GitLab Connectivity)

```bash
curl http://localhost:5000/ready
```

**Expected response (success):**
```json
{
  "status": "ready",
  "timestamp": "2026-01-30T10:30:00Z",
  "checks": {
    "gitlab_connected": true
  }
}
```

**Expected response (failure):**
```json
{
  "status": "not_ready",
  "timestamp": "2026-01-30T10:30:00Z",
  "checks": {
    "gitlab_connected": false,
    "gitlab_error": "Cannot connect to GitLab: ..."
  }
}
```

---

### 3. Configuration Endpoint

```bash
curl http://localhost:5000/api/v1/config
```

**Expected response:**
```json
{
  "gitlab_url": "https://gitlab.internal.company",
  "group_id": "engineering",
  "cache_enabled": true,
  "cache_ttl_minutes": 15,
  "available_periods": ["24h", "7d", "30d"]
}
```

---

### 4. GitLab Connection Test

This endpoint tests the GitLab connection and fetches real data from your GitLab instance.

```bash
curl http://localhost:5000/api/v1/gitlab/test
```

**Expected response:**
```json
{
  "status": "connected",
  "gitlab_url": "https://gitlab.internal.company",
  "group": {
    "id": 123,
    "name": "Engineering",
    "full_path": "engineering",
    "description": "Engineering team group",
    "visibility": "private"
  },
  "projects_count": 18,
  "timestamp": "2026-01-30T10:30:00Z"
}
```

---

### 5. Mock Metrics Overview

```bash
# Default (7 days)
curl http://localhost:5000/api/v1/metrics/overview

# 24 hours
curl "http://localhost:5000/api/v1/metrics/overview?period=24h"

# 30 days
curl "http://localhost:5000/api/v1/metrics/overview?period=30d"
```

**Expected response:**
```json
{
  "group_id": "engineering",
  "group_name": "Engineering",
  "period": "7d",
  "timestamp": "2026-01-30T10:30:00Z",
  "metrics": {
    "merge_requests": {
      "total": 156,
      "opened": 45,
      "merged": 38,
      "closed": 12,
      "trend": {
        "direction": "up",
        "percentage": 12.5
      }
    },
    "commits": {
      "total": 342,
      "avg_per_day": 48.9,
      "trend": {
        "direction": "up",
        "percentage": 8.3
      }
    },
    "pipelines": {
      "total": 234,
      "success": 198,
      "failed": 32,
      "success_rate": 0.846,
      "trend": {
        "direction": "up",
        "percentage": 5.2
      }
    },
    "issues": {
      "opened": 67,
      "closed": 54,
      "total_open": 245,
      "trend": {
        "direction": "up",
        "percentage": 15.2
      }
    },
    "contributors": {
      "total_active": 23,
      "new_contributors": 2
    },
    "projects": {
      "total_active": 18,
      "new_projects": 3
    }
  }
}
```

---

## Troubleshooting

### Issue: "Invalid configuration: GITLAB_URL environment variable is required"

**Solution:** Ensure `.env` file exists and contains required variables.

```bash
# Check if .env exists
ls -la .env

# Verify contents
cat .env
```

---

### Issue: GitLab connection fails (503 error)

**Possible causes:**

1. **Invalid GitLab URL**
   - Check `GITLAB_URL` is correct and accessible
   - Test: `curl https://your-gitlab.com`

2. **Invalid Token**
   - Verify token is valid and not expired
   - Check token has `read_api` scope
   - Test: `curl --header "PRIVATE-TOKEN: your_token" https://your-gitlab.com/api/v4/user`

3. **Network Issues**
   - Ensure application can reach GitLab server
   - Check firewall rules
   - Verify SSL certificates (if using HTTPS)

4. **Invalid Group ID**
   - Verify group exists
   - Check you have access to the group
   - Test: `curl --header "PRIVATE-TOKEN: your_token" https://your-gitlab.com/api/v4/groups/your-group-id`

---

### Issue: Module import errors

**Solution:** Ensure virtual environment is activated and dependencies installed.

```bash
# Activate virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt

# Verify installation
pip list
```

---

### Issue: Port already in use

**Solution:** Change port in `.env` or kill process using port 5000.

```bash
# Find process using port 5000
lsof -i :5000

# Kill process
kill -9 <PID>

# Or change port in .env
PORT=8080
```

---

## Code Quality Features

### 1. Structured Logging

All logs are output in JSON format for easy parsing:

```json
{
  "@timestamp": "2026-01-30T10:30:00.000Z",
  "level": "INFO",
  "logger": "gitlab-dashboard",
  "module": "gitlab_client",
  "function": "get_group_projects",
  "line": 123,
  "message": "Fetching projects for group engineering"
}
```

### 2. Error Handling

Consistent error responses across all endpoints:

```json
{
  "error": "Invalid period '1h'. Must be one of: ['24h', '7d', '30d']",
  "status_code": 400
}
```

### 3. Rate Limiting

Built-in rate limiting (configurable):
- 1000 requests per hour
- 100 requests per minute

### 4. Retry Logic

GitLab API client includes automatic retry with exponential backoff:
- Retries on: 429, 500, 502, 503, 504
- Max retries: 3 (configurable)
- Backoff factor: 1 second

### 5. Request Timeout

All GitLab API requests have timeout protection (default: 30 seconds)

---

## What's Next

**Step 2** will implement:
- Real metrics aggregation (replacing mock data)
- Redis caching layer
- Data models for metrics
- Complete API endpoints for:
  - Merge requests
  - Commits
  - Pipelines
  - Issues
  - Contributors
  - Projects

---

## Verification Checklist

Before moving to Step 2, verify:

- [ ] Application starts without errors
- [ ] `/health` endpoint returns 200
- [ ] `/ready` endpoint shows `gitlab_connected: true`
- [ ] `/api/v1/config` returns correct configuration
- [ ] `/api/v1/gitlab/test` returns group info and project count
- [ ] `/api/v1/metrics/overview` returns mock data
- [ ] Logs are visible in console (JSON format)
- [ ] No errors in logs

---

## Testing Script

Run this script to test all endpoints:

```bash
#!/bin/bash

BASE_URL="http://localhost:5000"

echo "Testing GitLab Dashboard Endpoints"
echo "==================================="
echo

echo "1. Health Check"
curl -s "$BASE_URL/health" | python -m json.tool
echo

echo "2. Readiness Check"
curl -s "$BASE_URL/ready" | python -m json.tool
echo

echo "3. Configuration"
curl -s "$BASE_URL/api/v1/config" | python -m json.tool
echo

echo "4. GitLab Connection Test"
curl -s "$BASE_URL/api/v1/gitlab/test" | python -m json.tool
echo

echo "5. Metrics Overview (7d)"
curl -s "$BASE_URL/api/v1/metrics/overview?period=7d" | python -m json.tool
echo

echo "All tests completed!"
```

Save as `test_endpoints.sh`, make executable, and run:

```bash
chmod +x test_endpoints.sh
./test_endpoints.sh
```

---

## Success Criteria

✅ **Step 1 is complete when:**

1. Application runs without errors
2. All health endpoints return 200
3. GitLab connection test succeeds
4. Mock metrics endpoint returns data
5. Logs are structured in JSON
6. No import errors or configuration issues

**Ready to proceed to Step 2!**
