# Complete GCP Deployment Guide for YellowSense MVP

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [GCP Setup](#gcp-setup)
3. [Deployment Options](#deployment-options)
4. [Option 1: Cloud Run (Recommended for Beginners)](#option-1-cloud-run-recommended)
5. [Option 2: App Engine](#option-2-app-engine)
6. [Option 3: Compute Engine (VM)](#option-3-compute-engine)
7. [Post-Deployment Steps](#post-deployment-steps)
8. [Cost Estimates](#cost-estimates)
9. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### 1. Google Account
- You need a Gmail/Google account
- Go to https://accounts.google.com/signup if you don't have one

### 2. GCP Free Tier
- Google Cloud offers **$300 free credits** for 90 days for new users
- Free tier includes limited free usage even after trial
- Credit card required for verification (won't be charged during free trial)

### 3. Required Software on Your Computer
Install these tools:

#### Git Bash (if on Windows)
- Download from: https://git-scm.com/download/win

#### Google Cloud SDK (gcloud CLI)
- Download from: https://cloud.google.com/sdk/docs/install
- Windows: Download the installer and run it
- Follow installation prompts
- **Important:** Check "Run gcloud init" at the end

#### Docker Desktop (Optional, for local testing)
- Download from: https://www.docker.com/products/docker-desktop
- Only needed if you want to test locally first

---

## GCP Setup

### Step 1: Create GCP Account
1. Go to https://console.cloud.google.com/
2. Click "Get started for free"
3. Sign in with your Google account
4. Enter billing information (for verification - you won't be charged)
5. Accept terms and conditions

### Step 2: Create a New Project
1. In GCP Console, click project dropdown (top bar)
2. Click "New Project"
3. Enter project name: `yellowsense-mvp`
4. Note your **Project ID** (e.g., `yellowsense-mvp-123456`)
5. Click "Create"

### Step 3: Enable Required APIs
Run these commands in your terminal/command prompt:

```bash
# Login to Google Cloud
gcloud auth login

# Set your project ID (replace with your actual project ID)
gcloud config set project yellowsense-mvp-123456

# Enable required APIs
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
gcloud services enable containerregistry.googleapis.com
```

---

## Deployment Options

### Comparison Table

| Feature | Cloud Run | App Engine | Compute Engine |
|---------|-----------|------------|----------------|
| **Difficulty** | Easiest | Easy | Moderate |
| **Setup Time** | 5-10 min | 10-15 min | 20-30 min |
| **Auto-scaling** | Yes | Yes | Manual |
| **Free Tier** | 2M requests/month | 28 hrs/day | 1 f1-micro instance |
| **Best For** | Beginners | Simple apps | Full control |
| **Cost** | Pay per request | Pay per hour | Pay per hour |

**Recommendation:** Start with **Cloud Run** - it's the easiest and most cost-effective.

---

## Option 1: Cloud Run (Recommended)

### What is Cloud Run?
- Serverless platform that runs containers
- Automatically scales from 0 to thousands of instances
- You only pay when requests are being processed
- Perfect for beginners!

### Step-by-Step Deployment

#### 1. Navigate to Backend Directory
```bash
cd D:\BPCL\yellowsense-mvp\backend
```

#### 2. Deploy Backend to Cloud Run
```bash
# Build and deploy in one command
gcloud run deploy yellowsense-backend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080
```

**What this does:**
- `yellowsense-backend` - Name of your service
- `--source .` - Build from current directory
- `--platform managed` - Use fully managed Cloud Run
- `--region us-central1` - Deploy to US Central region (you can change)
- `--allow-unauthenticated` - Make it publicly accessible
- `--port 8080` - Port your app runs on

**Wait time:** 3-5 minutes

**Output:** You'll get a URL like:
```
https://yellowsense-backend-abc123-uc.a.run.app
```

**SAVE THIS URL!** You'll need it for the frontend.

#### 3. Update Frontend Configuration
Open `D:\BPCL\yellowsense-mvp\frontend\.env.production`

Replace `YOUR_BACKEND_URL_HERE` with your backend URL:
```env
VITE_API_URL=https://yellowsense-backend-abc123-uc.a.run.app
```

#### 4. Update Frontend API Calls (Important!)
Open `D:\BPCL\yellowsense-mvp\frontend\src` and find where you make API calls.

Look for lines like:
```javascript
axios.get('http://localhost:5000/api/...')
```

Replace with:
```javascript
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000';
axios.get(`${API_URL}/api/...`)
```

#### 5. Deploy Frontend to Cloud Run
```bash
cd D:\BPCL\yellowsense-mvp\frontend

# Deploy frontend
gcloud run deploy yellowsense-frontend \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 80
```

**Output:** You'll get your final application URL:
```
https://yellowsense-frontend-xyz789-uc.a.run.app
```

**THIS IS YOUR PUBLIC URL!** Share this with anyone to access your app.

---

## Option 2: App Engine

### What is App Engine?
- Fully managed platform for running applications
- Easier than Compute Engine, similar to Cloud Run
- Good for traditional web apps

### Step-by-Step Deployment

#### 1. Deploy Backend
```bash
cd D:\BPCL\yellowsense-mvp\backend

# Initialize App Engine (first time only)
gcloud app create --region=us-central

# Deploy
gcloud app deploy app.yaml
```

Your backend URL will be:
```
https://yellowsense-mvp-123456.uc.r.appspot.com
```

#### 2. Deploy Frontend
```bash
cd D:\BPCL\yellowsense-mvp\frontend

# Build the frontend
npm run build

# Install App Engine static file handler
# Create app.yaml for frontend:
```

Create `D:\BPCL\yellowsense-mvp\frontend\app.yaml`:
```yaml
runtime: python39
handlers:
- url: /
  static_files: dist/index.html
  upload: dist/index.html

- url: /(.*)
  static_files: dist/\1
  upload: dist/(.*)
```

```bash
# Deploy frontend
gcloud app deploy
```

---

## Option 3: Compute Engine (VM)

### What is Compute Engine?
- Virtual machines (like a remote computer)
- Full control over the environment
- More complex but flexible

### Step-by-Step Deployment

#### 1. Create a VM Instance
```bash
gcloud compute instances create yellowsense-vm \
  --zone=us-central1-a \
  --machine-type=e2-medium \
  --image-family=ubuntu-2204-lts \
  --image-project=ubuntu-os-cloud \
  --boot-disk-size=20GB \
  --tags=http-server,https-server
```

#### 2. Configure Firewall
```bash
# Allow HTTP traffic
gcloud compute firewall-rules create allow-http \
  --allow tcp:80 \
  --target-tags http-server

# Allow custom port for backend
gcloud compute firewall-rules create allow-backend \
  --allow tcp:8080 \
  --target-tags http-server
```

#### 3. SSH into VM
```bash
gcloud compute ssh yellowsense-vm --zone=us-central1-a
```

#### 4. Install Dependencies on VM
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install -y nodejs

# Install Python
sudo apt install -y python3 python3-pip

# Install Nginx
sudo apt install -y nginx

# Install Git
sudo apt install -y git
```

#### 5. Clone and Setup Your Code
```bash
# Clone your repository (or upload files)
git clone YOUR_REPO_URL
cd yellowsense-mvp

# Setup backend
cd backend
pip3 install -r requirements.txt
nohup gunicorn --bind 0.0.0.0:8080 app:app &

# Setup frontend
cd ../frontend
npm install
npm run build

# Configure Nginx to serve frontend
sudo cp -r dist/* /var/www/html/
sudo systemctl restart nginx
```

#### 6. Get Your Public IP
```bash
gcloud compute instances describe yellowsense-vm \
  --zone=us-central1-a \
  --format='get(networkInterfaces[0].accessConfigs[0].natIP)'
```

Your app will be available at: `http://YOUR_VM_IP`

---

## Post-Deployment Steps

### 1. Test Your Application
Visit your deployment URL and test:
- Frontend loads correctly
- API calls work
- All features function properly

### 2. Set Up Custom Domain (Optional)
If you want a custom domain like `www.yourapp.com`:

1. Buy a domain from Namecheap, GoDaddy, or Google Domains
2. In GCP Console, go to "Network Services" > "Cloud DNS"
3. Create a DNS zone
4. Point your domain to GCP's name servers
5. Add A record pointing to your Cloud Run/VM IP

### 3. Enable HTTPS (SSL)
For Cloud Run: Automatic with custom domains
For VM: Use Let's Encrypt (free):
```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

### 4. Monitor Your Application
- GCP Console > Logging > Logs Explorer
- GCP Console > Monitoring > Metrics Explorer
- Set up alerts for errors/downtime

---

## Cost Estimates

### Cloud Run (Most Cost-Effective)
**Free Tier:**
- 2 million requests/month
- 360,000 GB-seconds/month
- 180,000 vCPU-seconds/month

**After Free Tier:**
- ~$0.00002400 per request
- Your app will likely stay in free tier!

**Estimated cost:** $0-5/month for low traffic

### App Engine
**Free Tier:**
- 28 instance hours/day (F1/F2 class)

**Estimated cost:** $0-20/month

### Compute Engine
**Free Tier:**
- 1 f1-micro instance (US regions only)

**Estimated cost:**
- Free tier: $0
- e2-medium: ~$25/month

---

## Troubleshooting

### Issue: "Permission denied" errors
**Solution:**
```bash
gcloud auth login
gcloud auth application-default login
```

### Issue: "API not enabled"
**Solution:**
```bash
gcloud services enable cloudbuild.googleapis.com
gcloud services enable run.googleapis.com
```

### Issue: Frontend can't connect to backend
**Solution:**
1. Check CORS is enabled in backend (already done in app.py)
2. Verify `.env.production` has correct backend URL
3. Rebuild frontend after updating env file

### Issue: Build fails
**Solution:**
1. Check Dockerfile syntax
2. Ensure all dependencies are in requirements.txt
3. Check build logs: `gcloud builds list`

### Issue: "Cannot find module" in Python
**Solution:**
Add missing packages to `requirements.txt`:
```bash
pip freeze > requirements.txt
```

### Issue: Port binding errors
**Solution:**
Cloud Run requires port 8080. Update your app:
```python
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
```

---

## Quick Commands Reference

### View deployed services
```bash
gcloud run services list
```

### View logs
```bash
gcloud run services logs read yellowsense-backend
```

### Delete a service
```bash
gcloud run services delete yellowsense-backend
```

### Update a deployment
```bash
gcloud run deploy yellowsense-backend --source .
```

---

## Next Steps

1. **Monitor your app:** Set up logging and monitoring
2. **Add authentication:** Implement user login
3. **Database:** Add Cloud SQL for persistent data
4. **CI/CD:** Set up GitHub Actions for automatic deployments
5. **Scaling:** Configure auto-scaling limits

---

## Support Resources

- **GCP Documentation:** https://cloud.google.com/docs
- **Cloud Run Docs:** https://cloud.google.com/run/docs
- **Pricing Calculator:** https://cloud.google.com/products/calculator
- **Support:** https://cloud.google.com/support

---

## Summary

**Recommended Path for Beginners:**
1. Create GCP account with $300 free credits
2. Install Google Cloud SDK
3. Deploy backend to Cloud Run
4. Deploy frontend to Cloud Run
5. Get your public URL and share!

**Total Time:** 15-30 minutes
**Cost:** Free (within free tier limits)

Good luck with your deployment! 🚀
