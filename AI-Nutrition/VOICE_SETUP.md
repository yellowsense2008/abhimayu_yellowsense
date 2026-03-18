# 🎤 NourishAI Voice Assistant - Complete Setup Guide

This guide will help you set up the complete voice-enabled NourishAI platform with Gemini AI and Google Cloud services.

## 📋 Prerequisites

- Python 3.8 or higher
- Google Cloud account (free tier available)
- Google AI Studio account (for Gemini)
- Modern web browser (Chrome/Edge recommended for voice features)

---

## 🚀 Quick Start (5 Steps)

###  Step 1: Install Dependencies

```bash
# Install all required packages
pip install -r requirements.txt
```

### Step 2: Get Gemini API Key

1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Click "Create API Key"
3. Copy the API key (starts with `AIzaSy...`)

### Step 3: Set Up Google Cloud

#### 3.1 Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com)
2. Create a new project or select existing one
3. Enable billing (required but free tier is generous)

#### 3.2 Enable Required APIs

In the Google Cloud Console:

1. Search for **"Cloud Text-to-Speech API"** → Click **Enable**
2. Search for **"Cloud Speech-to-Text API"** → Click **Enable**

#### 3.3 Create Service Account

1. Go to **IAM & Admin** → **Service Accounts**
2. Click **Create Service Account**
3. Name it: `nourishai-voice-service`
4. Grant roles:
   - **Cloud Speech Client**
   - **Cloud Text-to-Speech Client**
5. Click **Done**

#### 3.4 Download Credentials

1. Click on your new service account
2. Go to **Keys** tab
3. Click **Add Key** → **Create New Key**
4. Choose **JSON**
5. Download and save as `google_credentials.json` in the project root

### Step 4: Configure Environment

Create a `.env` file in the project root:

```bash
# Copy example file
cp .env.example .env
```

Edit `.env` and add your keys:

```env
# Gemini API Key (from Step 2)
GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXX

# Google Cloud Credentials (from Step 3)
GOOGLE_APPLICATION_CREDENTIALS=google_credentials.json

# Optional Settings
VOICE_GENDER=FEMALE
VOICE_LANGUAGE_CODE=en-IN
MAX_CONVERSATION_HISTORY=20
PROACTIVE_CHECK_IN_DAYS=3
EMERGENCY_ALERT_DAYS=3
```

### Step 5: Run the Application

```bash
# Terminal 1: Start the voice-enabled backend
python backend_voice.py

# Terminal 2: Start the voice-enabled dashboard
streamlit run dashboard_voice.py
```

🎉 **Done!** Open your browser to `http://localhost:8501`

---

## 💰 Cost Estimates

### Free Tier Limits

| Service | Free Tier | After Free Tier |
|---------|-----------|-----------------|
| **Gemini API** | 60 requests/min | Free (as of Jan 2024) |
| **Google TTS** | 1M chars/month | $4 per 1M chars |
| **Google STT** | 60 mins/month | $0.006 per 15 sec |

### Example Costs for 1000 Conversations

Assuming:
- Average conversation: 10 messages
- Average message: 50 words (~250 chars)
- Average voice input: 10 seconds

**Monthly Cost: ~$8** for 1000 full voice conversations

**Note:** Free tier covers ~200 conversations/month

---

## 🔧 Troubleshooting

### Issue: "Gemini API not configured"

**Solution:**
1. Check `.env` file exists with `GEMINI_API_KEY`
2. Verify API key is correct (starts with `AIzaSy`)
3. Restart backend: `python backend_voice.py`

### Issue: "Google Cloud credentials not found"

**Solution:**
1. Verify `google_credentials.json` is in project root
2. Check `.env` has correct path: `GOOGLE_APPLICATION_CREDENTIALS=google_credentials.json`
3. Ensure service account has correct roles

### Issue: "Speech recognition not supported"

**Solution:**
- Use Chrome or Edge browser (best support)
- Enable microphone permissions
- Use HTTPS in production (required for WebRTC)

### Issue: "Cannot connect to API"

**Solution:**
1. Ensure backend is running: `python backend_voice.py`
2. Check backend is on port 8000: `http://localhost:8000`
3. Check firewall isn't blocking port 8000

### Issue: "Translation errors"

**Solution:**
- Verify internet connection (uses Google Translate)
- Check language code is supported (see SUPPORTED_LANGUAGES)
- Fallback: System returns English if translation fails

---

## 🎤 Using the Voice Assistant

### Authentication

1. Open dashboard at `http://localhost:8501`
2. Click **"Voice Assistant"** tab
3. Enter your name in sidebar (e.g., "Priya", "Aarav")
4. Select language
5. Click **"Start Conversation"**

### Voice Input

1. Click the large **🎤 microphone button**
2. Button turns red and shows "Recording..."
3. Speak clearly in your selected language
4. Click again to stop (button shows ⏹️)
5. System processes and responds with voice

### Features Available

✅ **Voice input in 13 languages**
✅ **Voice output (auto-plays)**
✅ **Real-time transcription**
✅ **Waveform visualization**
✅ **Smart conversation mode detection**
✅ **Personalized recommendations**
✅ **Conversation summaries**
✅ **Proactive health alerts**
✅ **Profile sidebar with stats**
✅ **Quick reply buttons**

---

## 🌍 Supported Languages

| Code | Language | Voice Support |
|------|----------|---------------|
| `en` | English | ✅ |
| `hi` | Hindi (हिंदी) | ✅ |
| `ta` | Tamil (தமிழ்) | ✅ |
| `te` | Telugu (తెలుగు) | ✅ |
| `kn` | Kannada (ಕನ್ನಡ) | ✅ |
| `ml` | Malayalam (മലയാളം) | ✅ |
| `mr` | Marathi (मराठी) | ✅ |
| `bn` | Bengali (বাংলা) | ✅ |
| `gu` | Gujarati (ગુજરાતી) | ✅ |
| `pa` | Punjabi (ਪੰਜਾਬੀ) | ✅ |
| `or` | Odia (ଓଡ଼ିଆ) | ✅ |
| `as` | Assamese (অসমীয়া) | ✅ |
| `ur` | Urdu (اردو) | ✅ |

---

## 🤖 Conversation Modes

The AI automatically detects and switches between modes:

### Mode 1: Guided Nutritional Assessment
**Triggers:** "I ate...", "had breakfast", "meal", "food"

**Example:**
```
Bot: "What did you eat for breakfast today?"
You: "I had idli"
Bot: "Great! How many idlis did you have?"
You: "3 idlis"
Bot: "Did you have any sambhar or chutney with it?"
```

### Mode 2: Open Conversational Advice
**Triggers:** "not eating", "problem", "concerned", "help"

**Example:**
```
You: "My child is not eating well"
Bot: "I understand your concern. How old is your child?"
You: "4 years old"
Bot: "What does your child typically eat in a day?"
```

### Mode 3: Health Symptom Tracking
**Triggers:** "feeling weak", "tired", "sick", "unwell"

**Example:**
```
Bot: "How is your child feeling today?"
You: "Feeling weak"
Bot: "I'm sorry to hear that. Has your child been eating regularly?"
```

### Mode 4: Educational Content
**Default mode** for questions

**Example:**
```
You: "Why is protein important?"
Bot: "Protein is essential for growth and development..."
```

---

## 📊 API Endpoints

### Voice Endpoints

```bash
# Voice chat (audio input/output)
POST /voice/chat
Body: {
  "audio_data": "base64_encoded_audio",
  "language": "hi",
  "beneficiary_name": "Priya",
  "conversation_id": "conv_20240115..."
}

# Text chat (fallback)
POST /text/chat
Body: {
  "text": "I had rice and dal",
  "language": "hi",
  "beneficiary_name": "Priya",
  "conversation_id": "conv_20240115..."
}

# Authenticate beneficiary
POST /auth/beneficiary
Body: {
  "name": "Priya",
  "language": "hi"
}

# Get conversation summary
GET /conversation/summary/{conversation_id}

# Get alerts
GET /alerts?priority=high

# Get supported languages
GET /languages
```

### Legacy Endpoints (Still Available)

```bash
GET /dashboard/stats
GET /beneficiaries?risk_category=High&limit=100
```

---

## 🔐 Security Best Practices

### For Development
- ✅ Use `.env` file for secrets
- ✅ Never commit `.env` or `google_credentials.json`
- ✅ `.gitignore` already configured

### For Production
- 🔒 Use environment variables, not files
- 🔒 Restrict CORS to specific domains
- 🔒 Add authentication (JWT tokens)
- 🔒 Enable HTTPS (required for voice in production)
- 🔒 Rotate API keys regularly
- 🔒 Monitor API usage and costs
- 🔒 Add rate limiting

---

## 📈 Monitoring & Alerts

### Background Jobs

The system automatically runs background jobs every 6 hours:

1. **Proactive Check-ins**
   - Detects beneficiaries with no activity for 3+ days
   - Creates check-in alerts

2. **Emergency Alerts**
   - Monitors high-risk beneficiaries (score > 70)
   - Creates urgent alerts for intervention

### Viewing Alerts

```bash
# Get all alerts
curl http://localhost:8000/alerts

# Get high-priority only
curl http://localhost:8000/alerts?priority=high
```

---

## 🧪 Testing

### Test Voice Input

1. Open dashboard
2. Authenticate as "Test User"
3. Click microphone
4. Say: "I had rice and dal for lunch"
5. Verify:
   - ✅ Transcription appears in real-time
   - ✅ Bot responds intelligently
   - ✅ Audio plays automatically
   - ✅ Extracted data shows meal items

### Test Language Switching

1. Select "हिंदी (Hindi)"
2. Speak in Hindi: "मैंने रोटी और दाल खाई"
3. Verify:
   - ✅ Transcribes in Hindi
   - ✅ Bot responds in Hindi
   - ✅ Voice output in Hindi

### Test All Modes

1. **Assessment:** "I ate breakfast"
2. **Advice:** "My child won't eat vegetables"
3. **Symptom:** "Feeling very weak"
4. **Education:** "Tell me about nutrition"

---

## 📦 File Structure

```
AI-Nutrition/
├── backend_voice.py          # New voice-enabled backend
├── dashboard_voice.py         # New voice-enabled frontend
├── backend.py                 # Legacy backend (keep for compatibility)
├── dashboard.py               # Legacy dashboard (keep for compatibility)
├── .env                       # Your API keys (create this)
├── .env.example               # Template
├── google_credentials.json    # Your GCP credentials (create this)
├── requirements.txt           # All dependencies
├── conversation_logs.csv      # Auto-generated conversation history
├── alerts.csv                 # Auto-generated alerts
├── beneficiary_data.csv       # Existing beneficiary data
└── VOICE_SETUP.md            # This file
```

---

## 🆘 Getting Help

### Common Issues

1. **"Module not found"** → Run `pip install -r requirements.txt`
2. **"API key invalid"** → Check `.env` file format
3. **"Port already in use"** → Stop other instances or change port
4. **"No audio output"** → Check browser audio permissions

### Support Resources

- Google Cloud Console: https://console.cloud.google.com
- Google AI Studio: https://makersuite.google.com
- Google Cloud TTS Docs: https://cloud.google.com/text-to-speech/docs
- Google Cloud STT Docs: https://cloud.google.com/speech-to-text/docs
- Gemini API Docs: https://ai.google.dev/docs

---

## 🎉 Next Steps

Once setup is complete:

1. ✅ Test voice input/output
2. ✅ Try all 13 languages
3. ✅ Test all conversation modes
4. ✅ Review conversation summaries
5. ✅ Check proactive alerts
6. ✅ Monitor API usage in Google Cloud Console

---

## 📝 Development Notes

### Using Old vs New System

**Old System (Text-only):**
```bash
python backend.py          # Port 8000
streamlit run dashboard.py # Port 8501
```

**New System (Voice-enabled):**
```bash
python backend_voice.py          # Port 8000
streamlit run dashboard_voice.py # Port 8501
```

**Note:** Run ONE backend at a time (same port 8000)

### Switching Between Systems

To go back to old system:
1. Stop both servers (Ctrl+C)
2. Run old versions

To use new voice system:
1. Stop both servers (Ctrl+C)
2. Run new voice versions

---

## 🚀 Deployment (Production)

### Backend (Railway.app)

```bash
# Create Procfile
echo "web: python backend_voice.py" > Procfile

# Set environment variables in Railway dashboard
GEMINI_API_KEY=your_key
GOOGLE_APPLICATION_CREDENTIALS=/app/google_credentials.json
```

### Frontend (Streamlit Cloud)

1. Push to GitHub
2. Connect to Streamlit Cloud
3. Set main file: `dashboard_voice.py`
4. Add secrets in Streamlit Cloud dashboard

### Environment Variables for Production

```toml
# .streamlit/secrets.toml
GEMINI_API_KEY = "your_key"
GOOGLE_APPLICATION_CREDENTIALS = "google_credentials.json"
```

---

**🎤 Enjoy your Voice-Powered NourishAI Assistant!**

For questions or issues, check the troubleshooting section above.
