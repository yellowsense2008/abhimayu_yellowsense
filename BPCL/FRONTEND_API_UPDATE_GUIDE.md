# Frontend API Configuration Update Guide

## What We Need to Do

Your frontend components currently use hardcoded URLs like `http://localhost:5000`.
We need to update them to use the configuration file so they work in production.

## Files Created

1. `frontend/src/config.js` - API configuration
2. `frontend/.env.development` - Development environment variables
3. `frontend/.env.production` - Production environment variables (update with your backend URL)

## How to Update Components

### Step 1: Import the Config

At the top of each component file, add:
```javascript
import { API_BASE_URL } from '../config';
```

### Step 2: Replace Hardcoded URLs

Replace all instances of `'http://localhost:5000'` with `API_BASE_URL`

**Example:**

**Before:**
```javascript
const response = await fetch('http://localhost:5000/api/metrics');
```

**After:**
```javascript
const response = await fetch(`${API_BASE_URL}/api/metrics`);
```

## Files That Need Updates

Here are all the files and the changes needed:

### 1. `src/components/AlertDetailModal.jsx`
```javascript
// Add at top:
import { API_BASE_URL } from '../config';

// Line 48: Change to:
const response = await fetch(`${API_BASE_URL}/api/scenario-details/${alert.scenario_id}`);

// Line 61: Change to:
const response = await fetch(`${API_BASE_URL}/api/scenario-progress`);
```

### 2. `src/components/ComplianceDashboard.jsx`
```javascript
// Add at top:
import { API_BASE_URL } from '../config';

// Line 76: Change to:
const response = await fetch(`${API_BASE_URL}/api/compliance-data`);
```

### 3. `src/components/Dashboard.jsx`
```javascript
// Add at top:
import { API_BASE_URL } from '../config';

// Line 40: Change to:
const response = await fetch(`${API_BASE_URL}/api/metrics`);

// Line 51: Change to:
const response = await fetch(`${API_BASE_URL}/api/alerts`);
```

### 4. `src/components/DataProtectionDashboard.jsx`
```javascript
// Add at top:
import { API_BASE_URL } from '../config';

// Line 103: Change to:
const response = await fetch(`${API_BASE_URL}/api/data-protection`);
```

### 5. `src/components/DemoControls.jsx`
```javascript
// Add at top:
import { API_BASE_URL } from '../config';

// Line 8: Change to:
await fetch(`${API_BASE_URL}/api/trigger-scenario/${scenario}`, {

// Line 19: Change to:
await fetch(`${API_BASE_URL}/api/reset`, {
```

### 6. `src/components/FraudDashboard.jsx`
```javascript
// Add at top:
import { API_BASE_URL } from '../config';

// Line 154: Change to:
const response = await fetch(`${API_BASE_URL}/api/fraud-data`);
```

### 7. `src/components/OTDashboard.jsx`
```javascript
// Add at top:
import { API_BASE_URL } from '../config';

// Line 39: Change to:
const response = await fetch(`${API_BASE_URL}/api/ot-data`);
```

## Quick Find & Replace Method

If you want to do this quickly:

1. **In each file**, find all instances of `'http://localhost:5000` and replace with `` `${API_BASE_URL} ``
   - Note: Change from single quotes to backticks!

2. Don't forget to add the import at the top of each file:
   ```javascript
   import { API_BASE_URL } from '../config';
   ```

## After Updates

1. Test locally to ensure it still works:
   ```bash
   cd frontend
   npm run dev
   ```

2. Before deploying to GCP, update `.env.production`:
   ```env
   VITE_API_URL=https://your-backend-url-from-gcp.run.app
   ```

3. Build and deploy!

## Verification

After updating, your API calls should look like:
```javascript
fetch(`${API_BASE_URL}/api/endpoint`)
```

Not like:
```javascript
fetch('http://localhost:5000/api/endpoint')
```
