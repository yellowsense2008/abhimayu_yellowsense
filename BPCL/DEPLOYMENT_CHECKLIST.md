# GCP Deployment Quick Start Checklist

## Before You Start
- [ ] You have a Google account
- [ ] You have a credit card for GCP verification (won't be charged during free trial)

---

## Step 1: Install Required Tools (One-time setup)

### Install Google Cloud SDK
- [ ] Go to: https://cloud.google.com/sdk/docs/install
- [ ] Download the installer for your OS
- [ ] Run the installer
- [ ] Check "Run gcloud init" during installation
- [ ] Verify installation: Open terminal and type `gcloud --version`

---

## Step 2: Set Up GCP Account (One-time setup)

- [ ] Go to: https://console.cloud.google.com/
- [ ] Click "Get started for free"
- [ ] Enter billing info (gets you $300 free credits for 90 days)
- [ ] Accept terms and conditions

---

## Step 3: Create GCP Project

- [ ] In GCP Console, click the project dropdown (top left)
- [ ] Click "New Project"
- [ ] Name it: `yellowsense-mvp`
- [ ] Note your Project ID (e.g., `yellowsense-mvp-123456`)
- [ ] Click "Create"

---

## Step 4: Configure gcloud CLI

Open your terminal/command prompt and run these commands:

```bash
# Login to Google Cloud
gcloud auth login
```
- [ ] Browser opens → Sign in with your Google account → Allow access

```bash
# Set your project (replace with YOUR project ID)
gcloud config set project yellowsense-mvp-123456
```
- [ ] Command completes successfully

```bash
# Enable required APIs
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
```
- [ ] Wait for APIs to be enabled (takes 1-2 minutes)

---

## Step 5: Update Frontend Code

You need to update your frontend components to use the config file instead of hardcoded URLs.

### Option A: Manual Updates (Recommended - Learn what you're doing)
- [ ] Follow the instructions in `FRONTEND_API_UPDATE_GUIDE.md`
- [ ] Update each component file as shown
- [ ] Test locally: `cd frontend && npm run dev`

### Option B: Quick Find & Replace (Faster but less educational)
For each file in `frontend/src/components/`:
1. Add at the top (after other imports):
   ```javascript
   import { API_BASE_URL } from '../config';
   ```
2. Find and replace ALL instances of:
   - Find: `'http://localhost:5000`
   - Replace: `` `${API_BASE_URL} ``
   - Note: Use backticks (`) not single quotes (')!

Files to update:
- [ ] `AlertDetailModal.jsx`
- [ ] `ComplianceDashboard.jsx`
- [ ] `Dashboard.jsx`
- [ ] `DataProtectionDashboard.jsx`
- [ ] `DemoControls.jsx`
- [ ] `FraudDashboard.jsx`
- [ ] `OTDashboard.jsx`

---

## Step 6: Deploy Backend to Cloud Run

Open terminal and navigate to backend folder:

```bash
cd D:\BPCL\yellowsense-mvp\backend
```

Deploy:
```bash
gcloud run deploy yellowsense-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080
```

- [ ] Command is running (wait 3-5 minutes)
- [ ] Deployment successful
- [ ] Note your backend URL (looks like: `https://yellowsense-backend-xxxxx-uc.a.run.app`)
- [ ] **SAVE THIS URL - YOU NEED IT FOR NEXT STEP!**

Test backend:
- [ ] Open `https://YOUR-BACKEND-URL/api/metrics` in browser
- [ ] You should see JSON data

---

## Step 7: Update Frontend Environment Variable

- [ ] Open `D:\BPCL\yellowsense-mvp\frontend\.env.production`
- [ ] Replace `YOUR_BACKEND_URL_HERE` with your actual backend URL from Step 6
- [ ] Save the file

Example:
```env
VITE_API_URL=https://yellowsense-backend-abc123-uc.a.run.app
```

---

## Step 8: Deploy Frontend to Cloud Run

Navigate to frontend folder:

```bash
cd D:\BPCL\yellowsense-mvp\frontend
```

Deploy:
```bash
gcloud run deploy yellowsense-frontend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 80
```

- [ ] Command is running (wait 3-5 minutes)
- [ ] Deployment successful
- [ ] Note your frontend URL (looks like: `https://yellowsense-frontend-xxxxx-uc.a.run.app`)

---

## Step 9: Test Your Deployed Application

- [ ] Open your frontend URL in a browser
- [ ] Application loads correctly
- [ ] Dashboard displays data
- [ ] Click around and test features
- [ ] Check browser console for errors (F12 → Console tab)

---

## Step 10: Share Your Application!

Your app is now live on the internet! 🎉

**Your Public URL:** `https://yellowsense-frontend-xxxxx-uc.a.run.app`

- [ ] Share the link with others
- [ ] Test from different devices/networks

---

## Troubleshooting

### If deployment fails:
1. Check error message in terminal
2. Verify you're in the correct directory
3. Make sure all files are saved
4. Try running the command again

### If frontend shows errors:
1. Open browser console (F12)
2. Check if backend URL is correct in `.env.production`
3. Verify backend is deployed and working

### If backend API fails:
1. Check logs: `gcloud run services logs read yellowsense-backend`
2. Verify `requirements.txt` has all dependencies
3. Check if Python version matches

### Need help?
- Read `GCP_DEPLOYMENT_GUIDE.md` for detailed explanations
- Check GCP documentation: https://cloud.google.com/run/docs
- View deployment logs in GCP Console

---

## Cost Monitoring

- [ ] Go to: https://console.cloud.google.com/billing
- [ ] Set up budget alerts (recommended: $10/month)
- [ ] Enable billing email notifications

**Don't worry!** With Cloud Run's free tier (2M requests/month), you'll likely stay in free tier with low traffic.

---

## Future Improvements

Once deployed, consider:
- [ ] Set up a custom domain
- [ ] Enable HTTPS (automatic with Cloud Run)
- [ ] Set up monitoring and alerts
- [ ] Add authentication for admin features
- [ ] Set up CI/CD with GitHub Actions

---

## Summary

**Total time:** 30-60 minutes (first time)
**Cost:** $0 (within free tier)
**Result:** Your app running on the internet with a public URL!

---

## Quick Reference Commands

View all deployed services:
```bash
gcloud run services list
```

View logs:
```bash
gcloud run services logs read SERVICE-NAME
```

Delete a service:
```bash
gcloud run services delete SERVICE-NAME
```

Redeploy after changes:
```bash
gcloud run deploy SERVICE-NAME --source .
```

---

Good luck! 🚀
