# 🚀 GitLab Dashboard - Step 1 Quick Start

## What You Have

A complete, production-ready Flask backend with:
- ✅ GitLab API integration
- ✅ Health check endpoints
- ✅ Mock metrics API
- ✅ Structured logging
- ✅ Error handling
- ✅ Rate limiting

---

## 5-Minute Setup

### 1. Install
```bash
cd gitlab-dashboard
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure
```bash
cp .env.example .env
```

Edit `.env`:
```bash
GITLAB_URL=https://gitlab.com/
GITLAB_TOKEN=**************************
GITLAB_GROUP_ID=123237435
```

### 3. Run
```bash
python wsgi.py
```

### 4. Test
```bash
# New terminal
./test_endpoints.sh

# Or manually:
curl http://localhost:5000/health
curl http://localhost:5000/api/v1/gitlab/test
curl http://localhost:5000/api/v1/metrics/overview?period=7d
```

---

## Key Endpoints

| Endpoint | Purpose | Example |
|----------|---------|---------|
| `/health` | Basic health | `curl localhost:5000/health` |
| `/ready` | GitLab connectivity | `curl localhost:5000/ready` |
| `/api/v1/config` | Configuration | `curl localhost:5000/api/v1/config` |
| `/api/v1/gitlab/test` | Test GitLab API | `curl localhost:5000/api/v1/gitlab/test` |
| `/api/v1/metrics/overview` | Mock metrics | `curl localhost:5000/api/v1/metrics/overview` |

---

## File Guide

### Must Edit
- `.env` - Your GitLab credentials

### Main Code
- `app/__init__.py` - Flask app factory
- `app/config.py` - Configuration
- `app/services/gitlab_client.py` - GitLab API client
- `app/api/routes.py` - API endpoints
- `app/api/health.py` - Health checks

### Utilities
- `app/utils/logger.py` - Logging
- `app/utils/date_utils.py` - Date/time helpers

### Entry Point
- `wsgi.py` - Start the application

---

## Troubleshooting

### "Invalid configuration" error
→ Check `.env` file exists and has all required variables

### "Cannot connect to GitLab"
→ Verify `GITLAB_URL` is correct and accessible
→ Test: `curl https://your-gitlab.com`

### "Invalid token"
→ Check token has `read_api` scope
→ Test: `curl --header "PRIVATE-TOKEN: token" https://your-gitlab.com/api/v4/user`

### "Group not found"
→ Verify group ID/name is correct
→ Check you have access to the group

---

## What's Mock Data?

Currently, `/api/v1/metrics/overview` returns **mock (fake) data** for demonstration.

**Step 2** will replace this with **real data** from your GitLab instance.

---

## Next: Step 2

Once Step 1 is working, Step 2 will add:
- Redis caching
- Real metrics aggregation
- Data models
- Complete API endpoints

---

## Verification Checklist

Before proceeding to Step 2:

- [ ] `python wsgi.py` starts without errors
- [ ] `/health` returns `{"status": "healthy"}`
- [ ] `/ready` shows `"gitlab_connected": true`
- [ ] `/api/v1/gitlab/test` returns your group info
- [ ] `/api/v1/metrics/overview` returns mock data
- [ ] No errors in console logs

✅ **All checks passed? Ready for Step 2!**

---

## Support

- Full setup guide: `STEP1_SETUP.md`
- Project structure: `PROJECT_STRUCTURE.md`
- Code documentation: See docstrings in Python files
