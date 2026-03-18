# YellowSense MVP - GCP Deployment Guide

## Overview

This guide will help you deploy your YellowSense application from localhost to Google Cloud Platform (GCP) and get a public URL that anyone can access.

## What You're Deploying

```
┌─────────────────────────────────────────────┐
│         Your Application                    │
├─────────────────────────────────────────────┤
│                                             │
│  Frontend (React + Vite)                    │
│  ├─ Dashboard                               │
│  ├─ OT/IT Monitoring                        │
│  ├─ Fraud Detection                         │
│  └─ Alert Management                        │
│                                             │
│  Backend (Python Flask)                     │
│  ├─ REST API                                │
│  ├─ Data Generation                         │
│  ├─ Scenario Management                     │
│  └─ Alert System                            │
│                                             │
└─────────────────────────────────────────────┘
                    ↓
           Deploy to GCP
                    ↓
┌─────────────────────────────────────────────┐
│      Google Cloud Platform                  │
├─────────────────────────────────────────────┤
│                                             │
│  Backend on Cloud Run                       │
│  URL: yellowsense-backend-xxx.run.app       │
│  ├─ Auto-scaling                            │
│  ├─ HTTPS enabled                           │
│  └─ Always available                        │
│                                             │
│  Frontend on Cloud Run                      │
│  URL: yellowsense-frontend-xxx.run.app      │
│  ├─ Fast CDN delivery                       │
│  ├─ HTTPS enabled                           │
│  └─ Always available                        │
│                                             │
└─────────────────────────────────────────────┘
```

## Files Created for Deployment

### Backend Files
- `backend/Dockerfile` - Instructions for building backend container
- `backend/requirements.txt` - Python dependencies
- `backend/app.yaml` - App Engine configuration (alternative)
- `backend/app.py` - Updated to use PORT environment variable

### Frontend Files
- `frontend/Dockerfile` - Instructions for building frontend container
- `frontend/nginx.conf` - Web server configuration
- `frontend/.env.production` - Production environment variables
- `frontend/.env.development` - Development environment variables
- `frontend/src/config.js` - API configuration

### Other Files
- `.dockerignore` - Files to exclude from Docker builds

## Documentation Files

1. **DEPLOYMENT_CHECKLIST.md** ⭐ START HERE!
   - Step-by-step checklist
   - Quick and easy to follow
   - Perfect for beginners

2. **GCP_DEPLOYMENT_GUIDE.md**
   - Comprehensive detailed guide
   - Explains every step
   - Includes troubleshooting

3. **FRONTEND_API_UPDATE_GUIDE.md**
   - How to update frontend components
   - Detailed examples
   - Before/after code snippets

4. **This file (DEPLOYMENT_README.md)**
   - Overview and orientation
   - What to read next

## Quick Start

### If you're new to deployment:
1. Start with `DEPLOYMENT_CHECKLIST.md`
2. Follow it step by step
3. Refer to `GCP_DEPLOYMENT_GUIDE.md` if you need more details

### If you're experienced with cloud:
1. Install gcloud CLI
2. Update frontend components (see `FRONTEND_API_UPDATE_GUIDE.md`)
3. Run deployment commands:
   ```bash
   # Backend
   cd backend
   gcloud run deploy yellowsense-backend --source . --region us-central1 --allow-unauthenticated --port 8080

   # Frontend (update .env.production first!)
   cd ../frontend
   gcloud run deploy yellowsense-frontend --source . --region us-central1 --allow-unauthenticated --port 80
   ```

## What You'll Get

After successful deployment:

1. **Backend URL**: `https://yellowsense-backend-[random-id]-uc.a.run.app`
   - Your REST API endpoints
   - Accessible from anywhere
   - Auto-scales based on traffic

2. **Frontend URL**: `https://yellowsense-frontend-[random-id]-uc.a.run.app`
   - Your application interface
   - Share this link with anyone
   - Fast and responsive

## Deployment Options Comparison

| Option | Difficulty | Setup Time | Cost | Best For |
|--------|-----------|------------|------|----------|
| **Cloud Run** | Easy | 10 min | $0-5/mo | Beginners ⭐ |
| App Engine | Medium | 15 min | $0-20/mo | Traditional apps |
| Compute Engine | Hard | 30 min | $0-25/mo | Full control |

**Recommendation:** Use Cloud Run (covered in the guides)

## Cost Breakdown

### Free Tier (First 90 Days)
- $300 in free credits
- Plenty for testing and development
- No charges during trial

### After Free Tier (Cloud Run)
- **First 2 million requests/month:** FREE
- **After that:** ~$0.000024 per request
- **Typical small app:** $0-5/month

## Prerequisites

Before you start, you need:

1. **Google Account** (Gmail)
   - Sign up at: https://accounts.google.com/signup

2. **Credit Card** (for verification)
   - Won't be charged during free trial
   - Required by GCP for identity verification

3. **Google Cloud SDK** (install during setup)
   - Windows: Download installer
   - Mac: `brew install google-cloud-sdk`
   - Linux: `snap install google-cloud-sdk`

## Common Questions

### Q: Will I be charged?
A: No, if you stay within free tier limits (2M requests/month). You get $300 free credits for 90 days.

### Q: Can I use a custom domain?
A: Yes! You can map `www.yourapp.com` to your Cloud Run service. See GCP_DEPLOYMENT_GUIDE.md for details.

### Q: How long does deployment take?
A: First time: 30-60 minutes (including setup)
    Subsequent deploys: 5-10 minutes

### Q: What if something breaks?
A: Check the Troubleshooting section in `GCP_DEPLOYMENT_GUIDE.md`

### Q: Can I deploy from Windows?
A: Yes! All guides work on Windows, Mac, and Linux.

### Q: Do I need to know Docker?
A: No! Cloud Run builds containers automatically from your code.

### Q: How do I update my app after deployment?
A: Just run the deploy command again. Cloud Run does a rolling update with zero downtime.

### Q: Is my data secure?
A: Yes! Cloud Run provides:
- HTTPS encryption
- DDoS protection
- Regular security updates
- Isolated containers

## Architecture After Deployment

```
┌────────────┐
│   Users    │
└──────┬─────┘
       │
       ▼
┌─────────────────────┐
│  Frontend (Cloud Run) │  ← https://your-app.run.app
│  - React App         │
│  - Nginx Server      │
└──────┬──────────────┘
       │ API Calls
       ▼
┌─────────────────────┐
│  Backend (Cloud Run)  │  ← https://your-api.run.app
│  - Flask API         │
│  - Auto-scaling      │
└─────────────────────┘
```

## Support and Resources

- **Official GCP Docs:** https://cloud.google.com/docs
- **Cloud Run Docs:** https://cloud.google.com/run/docs
- **Pricing Calculator:** https://cloud.google.com/products/calculator
- **Free Tier Details:** https://cloud.google.com/free

## Next Steps

1. Read `DEPLOYMENT_CHECKLIST.md`
2. Install Google Cloud SDK
3. Create GCP account
4. Follow the checklist
5. Deploy your app!
6. Share your public URL!

## Maintenance

### Viewing Logs
```bash
gcloud run services logs read yellowsense-backend
```

### Updating Your App
```bash
# Make your code changes, then:
cd backend  # or frontend
gcloud run deploy SERVICE-NAME --source .
```

### Monitoring Costs
- Visit: https://console.cloud.google.com/billing
- Set up budget alerts
- Monitor usage daily

### Stopping Your App (to save costs)
```bash
# Delete services
gcloud run services delete yellowsense-backend
gcloud run services delete yellowsense-frontend
```

You can always redeploy later!

## Success Checklist

After deployment, verify:
- [ ] Frontend loads in browser
- [ ] Dashboard shows data
- [ ] API calls work
- [ ] No console errors
- [ ] Share link works on mobile
- [ ] App accessible from different networks

---

## Ready to Deploy?

Start with: **DEPLOYMENT_CHECKLIST.md** 🚀

Good luck!
