from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np
import joblib
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
import json
import io
import base64

# Google Cloud & Gemini
try:
    import google.generativeai as genai
    from google.cloud import texttospeech
    from google.cloud import speech
    GOOGLE_APIS_AVAILABLE = True
except ImportError:
    GOOGLE_APIS_AVAILABLE = False
    print("[WARNING] Google Cloud APIs not installed. Install: pip install -r requirements.txt")

# Deep translator for fallback
from deep_translator import GoogleTranslator

# Background scheduler
from apscheduler.schedulers.background import BackgroundScheduler

# ==================== CONFIGURATION ====================

# Get script directory for relative paths FIRST
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(SCRIPT_DIR)  # Change to script directory

# Now load environment variables from .env file (override existing)
load_dotenv(os.path.join(SCRIPT_DIR, '.env'), override=True)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "google_credentials.json")
# Make path absolute if relative
if not os.path.isabs(GOOGLE_CREDENTIALS_PATH):
    GOOGLE_CREDENTIALS_PATH = os.path.join(SCRIPT_DIR, GOOGLE_CREDENTIALS_PATH)
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GOOGLE_CREDENTIALS_PATH

app = FastAPI(title="NourishAI Voice Intelligence API", version="2.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Gemini - Try multiple models in order of preference
if GEMINI_API_KEY and GOOGLE_APIS_AVAILABLE:
    genai.configure(api_key=GEMINI_API_KEY)

    # Try models in order - some may have quota available
    models_to_try = [
        'gemini-2.5-flash',      # Newest, might have quota
        'gemini-exp-1206',       # Experimental
        'gemini-2.0-flash-exp',  # Experimental
        'gemini-2.0-flash',      # Standard
    ]

    gemini_model = None
    for model_name in models_to_try:
        try:
            test_model = genai.GenerativeModel(model_name)
            # Quick test to check quota
            test_model.generate_content("hi")
            gemini_model = test_model
            print(f"[OK] Using {model_name}")
            break
        except Exception as e:
            print(f"[SKIP] {model_name}: quota/error")
            continue

    if not gemini_model:
        print("[ERROR] All Gemini models quota exceeded! Wait or upgrade plan.")
else:
    gemini_model = None
    print("[WARNING] Gemini API not configured. Set GEMINI_API_KEY in .env file")

# Initialize Google Cloud clients
print(f"[DEBUG] GOOGLE_APIS_AVAILABLE: {GOOGLE_APIS_AVAILABLE}")
print(f"[DEBUG] GOOGLE_CREDENTIALS_PATH: {GOOGLE_CREDENTIALS_PATH}")
print(f"[DEBUG] Path exists: {os.path.exists(GOOGLE_CREDENTIALS_PATH)}")
if GOOGLE_APIS_AVAILABLE and os.path.exists(GOOGLE_CREDENTIALS_PATH):
    try:
        tts_client = texttospeech.TextToSpeechClient()
        stt_client = speech.SpeechClient()
        print("[OK] Google TTS/STT clients initialized successfully")
    except Exception as e:
        tts_client = None
        stt_client = None
        print(f"[ERROR] Failed to initialize Google Cloud clients: {e}")
else:
    tts_client = None
    stt_client = None
    print("[WARNING] Google Cloud credentials not found. Place google_credentials.json in root")

# Load ML models
try:
    score_model = joblib.load('risk_score_model.pkl')
    cat_model = joblib.load('risk_category_model.pkl')
    le_age = joblib.load('encoder_age.pkl')
    le_region = joblib.load('encoder_region.pkl')
    le_gender = joblib.load('encoder_gender.pkl')
except Exception as e:
    print(f"[WARNING] Error loading ML models: {e}")

# Load beneficiary data
try:
    df_beneficiaries = pd.read_csv('beneficiary_data.csv')
except Exception as e:
    print(f"[WARNING] Error loading beneficiary data: {e}")
    df_beneficiaries = pd.DataFrame()

# Conversation logs
CONVERSATION_LOG_FILE = 'conversation_logs.csv'
if not os.path.exists(CONVERSATION_LOG_FILE):
    pd.DataFrame(columns=[
        'conversation_id', 'beneficiary_id', 'beneficiary_name', 'timestamp',
        'role', 'message_text', 'message_audio_url', 'language',
        'mode', 'extracted_data'
    ]).to_csv(CONVERSATION_LOG_FILE, index=False)

# Supported languages
SUPPORTED_LANGUAGES = {
    'en': 'English',
    'hi': 'हिंदी (Hindi)',
    'ta': 'தமிழ் (Tamil)',
    'te': 'తెలుగు (Telugu)',
    'kn': 'ಕನ್ನಡ (Kannada)',
    'ml': 'മലയാളം (Malayalam)',
    'mr': 'मराठी (Marathi)',
    'bn': 'বাংলা (Bengali)',
    'gu': 'ગુજરાતી (Gujarati)',
    'pa': 'ਪੰਜਾਬੀ (Punjabi)',
    'or': 'ଓଡ଼ିଆ (Odia)',
    'as': 'অসমীয়া (Assamese)',
    'ur': 'اردو (Urdu)'
}

# Voice settings for Google TTS
VOICE_SETTINGS = {
    'en': ('en-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'hi': ('hi-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'ta': ('ta-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'te': ('te-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'kn': ('kn-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'ml': ('ml-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'mr': ('mr-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'bn': ('bn-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'gu': ('gu-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'pa': ('pa-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'or': ('or-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'as': ('as-IN', texttospeech.SsmlVoiceGender.FEMALE),
    'ur': ('ur-PK', texttospeech.SsmlVoiceGender.FEMALE),
}

# ==================== PYDANTIC MODELS ====================

class VoiceInput(BaseModel):
    audio_data: str  # base64 encoded audio
    language: str = "en"
    beneficiary_name: Optional[str] = None
    conversation_id: Optional[str] = None

class TextInput(BaseModel):
    text: str
    language: str = "en"
    beneficiary_name: Optional[str] = None
    conversation_id: Optional[str] = None
    return_audio: bool = True  # Return audio by default for voice bot

class VoiceResponse(BaseModel):
    text: str
    audio_base64: str
    conversation_id: str
    beneficiary_id: Optional[str] = None
    mode: str  # 'assessment', 'advice', 'symptom', 'education'
    extracted_data: Optional[Dict[str, Any]] = None
    suggestions: Optional[List[str]] = None

class BeneficiaryAuth(BaseModel):
    name: str
    language: str = "en"

class ConversationSummary(BaseModel):
    conversation_id: str
    beneficiary_name: str
    start_time: str
    end_time: str
    total_messages: int
    mode: str
    key_points: List[str]
    extracted_meals: List[Dict[str, Any]]
    recommendations: List[str]

class Alert(BaseModel):
    alert_id: str
    beneficiary_id: str
    beneficiary_name: str
    alert_type: str  # 'check_in', 'emergency', 'progress'
    message: str
    priority: str  # 'high', 'medium', 'low'
    timestamp: str

# ==================== HELPER FUNCTIONS ====================

def translate_text(text: str, target_lang: str = 'en', source_lang: str = 'auto') -> str:
    """Translate text using Google Translate"""
    if target_lang == 'en' or target_lang == source_lang:
        return text
    try:
        translator = GoogleTranslator(source=source_lang, target=target_lang)
        return translator.translate(text)
    except Exception as e:
        print(f"Translation error: {e}")
        return text

def find_beneficiary_by_name(name: str) -> Optional[Dict[str, Any]]:
    """Find beneficiary by name (fuzzy match)"""
    name_lower = name.lower().strip()

    # Exact match
    exact_match = df_beneficiaries[df_beneficiaries['name'].str.lower() == name_lower]
    if len(exact_match) > 0:
        return exact_match.iloc[0].to_dict()

    # Partial match
    partial_match = df_beneficiaries[df_beneficiaries['name'].str.lower().str.contains(name_lower)]
    if len(partial_match) > 0:
        return partial_match.iloc[0].to_dict()

    return None

def get_beneficiary_context(beneficiary_id: str) -> Dict[str, Any]:
    """Get full context for a beneficiary"""
    beneficiary = df_beneficiaries[df_beneficiaries['beneficiary_id'] == beneficiary_id]
    if len(beneficiary) == 0:
        return {}

    ben_data = beneficiary.iloc[0].to_dict()

    # Get recent meals from conversation logs
    if os.path.exists(CONVERSATION_LOG_FILE):
        conv_df = pd.read_csv(CONVERSATION_LOG_FILE)
        recent_convs = conv_df[
            (conv_df['beneficiary_id'] == beneficiary_id) &
            (conv_df['extracted_data'].notna())
        ].tail(10)
        ben_data['recent_conversations'] = recent_convs.to_dict('records')
    else:
        ben_data['recent_conversations'] = []

    return ben_data

def detect_conversation_mode(text: str) -> str:
    """Detect which conversation mode to use based on user input"""
    text_lower = text.lower()

    # Keywords for each mode
    assessment_keywords = ['ate', 'eating', 'had', 'meal', 'breakfast', 'lunch', 'dinner', 'food', 'खाया', 'खाना']
    advice_keywords = ['help', 'not eating', 'problem', 'concern', 'worried', 'मदद', 'समस्या']
    symptom_keywords = ['feeling', 'weak', 'tired', 'sick', 'ill', 'unwell', 'कमजोर', 'बीमार']

    # Count matches
    assessment_score = sum(1 for kw in assessment_keywords if kw in text_lower)
    advice_score = sum(1 for kw in advice_keywords if kw in text_lower)
    symptom_score = sum(1 for kw in symptom_keywords if kw in text_lower)

    # Determine mode
    if symptom_score > 0:
        return 'symptom'
    elif advice_score > 0:
        return 'advice'
    elif assessment_score > 0:
        return 'assessment'
    else:
        return 'education'  # Default

def build_gemini_prompt(mode: str, user_message: str, beneficiary_context: Dict[str, Any],
                       conversation_history: List[Dict[str, str]], language: str) -> str:
    """Build FAST, concise prompt for Gemini - optimized for speed"""

    lang_name = SUPPORTED_LANGUAGES.get(language, 'English')

    # SHORTER prompt for faster response
    prompt = f"""You are NourishAI, a friendly Indian nutrition assistant. Keep responses SHORT (2-3 sentences max).

RULES: Respond in {lang_name}. Be warm. Give practical advice. Ask ONE follow-up question.

"""

    # Add minimal context
    if beneficiary_context:
        name = beneficiary_context.get('name', 'friend')
        risk = beneficiary_context.get('risk_category', 'unknown')
        prompt += f"User: {name}, Risk: {risk}\n"

    # Add only last 2 messages of history for context
    if conversation_history:
        for msg in conversation_history[-2:]:
            prompt += f"{msg['role']}: {msg['message']}\n"

    prompt += f"""
User says: {user_message}

Reply briefly in {lang_name} (2-3 sentences), then ask one question. End with JSON if meal mentioned:
```json
{{"meal_items":[],"food_groups":[],"diversity_score":0}}
```"""

    return prompt

def extract_json_from_response(response_text: str) -> Optional[Dict[str, Any]]:
    """Extract JSON data from Gemini response"""
    try:
        # Find JSON block
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            json_str = response_text[json_start:json_end].strip()
            return json.loads(json_str)
        return None
    except Exception as e:
        print(f"JSON extraction error: {e}")
        return None

def get_conversation_history(conversation_id: str, limit: int = 10) -> List[Dict[str, str]]:
    """Get recent conversation history"""
    if not os.path.exists(CONVERSATION_LOG_FILE):
        return []

    conv_df = pd.read_csv(CONVERSATION_LOG_FILE)
    history = conv_df[conv_df['conversation_id'] == conversation_id].tail(limit)

    return [
        {'role': row['role'], 'message': row['message_text']}
        for _, row in history.iterrows()
    ]

def save_conversation_message(conversation_id: str, beneficiary_id: Optional[str],
                              beneficiary_name: Optional[str], role: str, message: str,
                              language: str, mode: str, audio_url: Optional[str] = None,
                              extracted_data: Optional[Dict] = None):
    """Save conversation message to CSV"""
    new_row = {
        'conversation_id': conversation_id,
        'beneficiary_id': beneficiary_id or '',
        'beneficiary_name': beneficiary_name or '',
        'timestamp': datetime.now().isoformat(),
        'role': role,
        'message_text': message,
        'message_audio_url': audio_url or '',
        'language': language,
        'mode': mode,
        'extracted_data': json.dumps(extracted_data) if extracted_data else ''
    }

    df_new = pd.DataFrame([new_row])
    df_new.to_csv(CONVERSATION_LOG_FILE, mode='a', header=False, index=False)

def text_to_speech(text: str, language: str = 'en') -> bytes:
    """Convert text to speech using Google Cloud TTS"""
    if not tts_client:
        raise HTTPException(status_code=503, detail="Text-to-Speech service not available")

    # Get voice settings for language
    lang_code, gender = VOICE_SETTINGS.get(language, ('en-IN', texttospeech.SsmlVoiceGender.FEMALE))

    synthesis_input = texttospeech.SynthesisInput(text=text)

    voice = texttospeech.VoiceSelectionParams(
        language_code=lang_code,
        ssml_gender=gender
    )

    audio_config = texttospeech.AudioConfig(
        audio_encoding=texttospeech.AudioEncoding.MP3,
        speaking_rate=0.95,  # Slightly slower for clarity
        pitch=0.0
    )

    response = tts_client.synthesize_speech(
        input=synthesis_input,
        voice=voice,
        audio_config=audio_config
    )

    return response.audio_content

def speech_to_text(audio_data: bytes, language: str = 'en') -> str:
    """Convert speech to text using Google Cloud STT"""
    if not stt_client:
        raise HTTPException(status_code=503, detail="Speech-to-Text service not available")

    lang_code, _ = VOICE_SETTINGS.get(language, ('en-IN', None))

    audio = speech.RecognitionAudio(content=audio_data)
    config = speech.RecognitionConfig(
        encoding=speech.RecognitionConfig.AudioEncoding.WEBM_OPUS,
        sample_rate_hertz=48000,
        language_code=lang_code,
        enable_automatic_punctuation=True,
    )

    response = stt_client.recognize(config=config, audio=audio)

    if response.results:
        return response.results[0].alternatives[0].transcript
    return ""

def generate_quick_replies(mode: str, language: str) -> List[str]:
    """Generate suggested quick reply buttons"""
    replies_en = {
        'assessment': [
            "I had breakfast",
            "Tell me about my meals",
            "What should I eat?"
        ],
        'advice': [
            "My child won't eat vegetables",
            "Need meal ideas",
            "How to increase appetite?"
        ],
        'symptom': [
            "Child is feeling weak",
            "Loss of appetite",
            "Everything is fine"
        ],
        'education': [
            "Tell me about protein",
            "Why is diversity important?",
            "What are food groups?"
        ]
    }

    replies = replies_en.get(mode, replies_en['assessment'])

    # Translate to user's language
    if language != 'en':
        replies = [translate_text(r, target_lang=language) for r in replies]

    return replies

# ==================== BACKGROUND JOBS ====================

def check_proactive_alerts():
    """Background job to check for proactive alerts"""
    try:
        alerts = []

        # Check for inactivity (no conversation in X days)
        if os.path.exists(CONVERSATION_LOG_FILE):
            conv_df = pd.read_csv(CONVERSATION_LOG_FILE)
            conv_df['timestamp'] = pd.to_datetime(conv_df['timestamp'])

            # Last activity per beneficiary
            last_activity = conv_df.groupby('beneficiary_id')['timestamp'].max()

            cutoff_date = datetime.now() - timedelta(days=3)

            for ben_id, last_time in last_activity.items():
                if last_time < cutoff_date:
                    ben_data = df_beneficiaries[df_beneficiaries['beneficiary_id'] == ben_id]
                    if len(ben_data) > 0:
                        alerts.append({
                            'alert_id': f"checkin_{ben_id}_{datetime.now().strftime('%Y%m%d')}",
                            'beneficiary_id': ben_id,
                            'beneficiary_name': ben_data.iloc[0]['name'],
                            'alert_type': 'check_in',
                            'message': f"No activity for 3+ days. Check in with {ben_data.iloc[0]['name']}",
                            'priority': 'medium',
                            'timestamp': datetime.now().isoformat()
                        })

        # Check for high-risk beneficiaries
        high_risk = df_beneficiaries[df_beneficiaries['risk_category'] == 'High']
        for _, ben in high_risk.iterrows():
            if ben['risk_score'] > 70:
                alerts.append({
                    'alert_id': f"emergency_{ben['beneficiary_id']}_{datetime.now().strftime('%Y%m%d')}",
                    'beneficiary_id': ben['beneficiary_id'],
                    'beneficiary_name': ben['name'],
                    'alert_type': 'emergency',
                    'message': f"URGENT: {ben['name']} has very high risk score ({ben['risk_score']}/100)",
                    'priority': 'high',
                    'timestamp': datetime.now().isoformat()
                })

        # Save alerts to file
        if alerts:
            alerts_df = pd.DataFrame(alerts)
            alerts_file = 'alerts.csv'
            if os.path.exists(alerts_file):
                alerts_df.to_csv(alerts_file, mode='a', header=False, index=False)
            else:
                alerts_df.to_csv(alerts_file, index=False)

    except Exception as e:
        print(f"Error in proactive alerts: {e}")

# Initialize background scheduler
scheduler = BackgroundScheduler()
scheduler.add_job(check_proactive_alerts, 'interval', hours=6)  # Run every 6 hours
scheduler.start()

# ==================== API ROUTES ====================

@app.get("/")
def root():
    return {
        "message": "NourishAI Voice Intelligence API",
        "version": "2.0",
        "features": [
            "Voice input/output",
            "Gemini-powered conversations",
            "Smart mode detection",
            "Multi-language support (13 languages)",
            "Proactive alerts",
            "Conversation summaries"
        ],
        "status": {
            "gemini": "available" if gemini_model else "not configured",
            "google_tts": "available" if tts_client else "not configured",
            "google_stt": "available" if stt_client else "not configured"
        }
    }

@app.post("/voice/chat")
async def voice_chat(input_data: VoiceInput):
    """Main voice chat endpoint"""
    try:
        # Decode audio
        audio_bytes = base64.b64decode(input_data.audio_data)

        # Speech to text
        user_text = speech_to_text(audio_bytes, input_data.language)

        if not user_text:
            raise HTTPException(status_code=400, detail="Could not transcribe audio")

        # Process as text
        text_input = TextInput(
            text=user_text,
            language=input_data.language,
            beneficiary_name=input_data.beneficiary_name,
            conversation_id=input_data.conversation_id
        )

        response = await text_chat(text_input)

        # Convert response to speech
        audio_content = text_to_speech(response['text'], input_data.language)
        audio_base64 = base64.b64encode(audio_content).decode('utf-8')

        response['audio_base64'] = audio_base64

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/text/chat")
async def text_chat(input_data: TextInput):
    """Text-based chat endpoint"""
    try:
        # Generate conversation ID if not provided
        conversation_id = input_data.conversation_id or f"conv_{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Handle greeting messages - just generate TTS, no AI processing
        if input_data.text.startswith("[GREETING]"):
            greeting_text = input_data.text.replace("[GREETING]", "").strip()
            response_data = {
                "text": greeting_text,
                "conversation_id": conversation_id,
                "beneficiary_id": None,
                "mode": "greeting",
                "extracted_data": None,
                "suggestions": generate_quick_replies("assessment", input_data.language)
            }

            if input_data.return_audio:
                try:
                    audio_content = text_to_speech(greeting_text, input_data.language)
                    audio_base64 = base64.b64encode(audio_content).decode('utf-8')
                    response_data['audio_base64'] = audio_base64
                except Exception as audio_error:
                    print(f"[WARNING] Greeting audio generation failed: {audio_error}")
                    response_data['audio_base64'] = None

            return response_data

        # Find beneficiary if name provided
        beneficiary_context = {}
        beneficiary_id = None
        if input_data.beneficiary_name:
            ben_data = find_beneficiary_by_name(input_data.beneficiary_name)
            if ben_data:
                beneficiary_id = ben_data['beneficiary_id']
                beneficiary_context = get_beneficiary_context(beneficiary_id)

        # Detect conversation mode
        mode = detect_conversation_mode(input_data.text)

        # Get conversation history
        history = get_conversation_history(conversation_id)

        # Build prompt for Gemini
        if gemini_model:
            prompt = build_gemini_prompt(mode, input_data.text, beneficiary_context,
                                        history, input_data.language)

            # Get response from Gemini with timing
            import time
            start_time = time.time()
            response = gemini_model.generate_content(prompt)
            gemini_time = time.time() - start_time
            print(f"[TIMING] Gemini response: {gemini_time:.2f}s")

            bot_response = response.text

            # Extract structured data
            extracted_data = extract_json_from_response(bot_response)

            # Clean response (remove JSON block)
            if "```json" in bot_response:
                bot_response = bot_response[:bot_response.find("```json")].strip()
        else:
            # Fallback response if Gemini not available
            bot_response = translate_text(
                f"Thank you for sharing. I'm here to help you track meals and provide nutrition guidance. "
                f"Can you tell me more about what you ate today?",
                target_lang=input_data.language
            )
            extracted_data = None

        # Generate quick replies
        suggestions = generate_quick_replies(mode, input_data.language)

        # Save conversation
        save_conversation_message(
            conversation_id, beneficiary_id, input_data.beneficiary_name,
            'user', input_data.text, input_data.language, mode
        )
        save_conversation_message(
            conversation_id, beneficiary_id, input_data.beneficiary_name,
            'assistant', bot_response, input_data.language, mode,
            extracted_data=extracted_data
        )

        # Generate audio response if requested
        response_data = {
            "text": bot_response,
            "conversation_id": conversation_id,
            "beneficiary_id": beneficiary_id,
            "mode": mode,
            "extracted_data": extracted_data,
            "suggestions": suggestions
        }

        if input_data.return_audio:
            try:
                import time
                tts_start = time.time()
                audio_content = text_to_speech(bot_response, input_data.language)
                audio_base64 = base64.b64encode(audio_content).decode('utf-8')
                tts_time = time.time() - tts_start
                print(f"[TIMING] TTS generation: {tts_time:.2f}s")
                response_data['audio_base64'] = audio_base64
            except Exception as audio_error:
                print(f"[WARNING] Audio generation failed: {audio_error}")
                # Continue without audio - don't fail the request
                response_data['audio_base64'] = None

        return response_data

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/beneficiary")
def authenticate_beneficiary(auth_data: BeneficiaryAuth):
    """Authenticate beneficiary by name"""
    try:
        ben_data = find_beneficiary_by_name(auth_data.name)

        if not ben_data:
            # Create welcome message for new user - more conversational
            welcome_message = translate_text(
                f"Hello! Nice to meet you! I'm NourishAI, your personal nutrition assistant. "
                f"I can help you track your meals, give nutrition advice, and answer your health questions. "
                f"To get started, can you tell me - what did you eat for your last meal? "
                f"Or if you prefer, you can ask me any questions about nutrition!",
                target_lang=auth_data.language
            )
            return {
                "found": False,
                "message": welcome_message,
                "beneficiary_id": None,
                "beneficiary_data": None
            }

        # Get full context
        context = get_beneficiary_context(ben_data['beneficiary_id'])

        # Create personalized welcome - more conversational with specific questions
        welcome_message = translate_text(
            f"Welcome back {ben_data['name']}! Great to see you again! "
            f"I remember you're {ben_data['age_group']} from {ben_data['region']}. "
            f"Your current nutrition risk level is {ben_data['risk_category']}. "
            f"Let's continue our conversation - have you eaten anything today? "
            f"Or would you like to know more about improving your nutrition?",
            target_lang=auth_data.language
        )

        return {
            "found": True,
            "message": welcome_message,
            "beneficiary_id": ben_data['beneficiary_id'],
            "beneficiary_data": context
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/conversation/summary/{conversation_id}")
def get_conversation_summary(conversation_id: str):
    """Get summary of a conversation"""
    try:
        if not os.path.exists(CONVERSATION_LOG_FILE):
            raise HTTPException(status_code=404, detail="No conversations found")

        conv_df = pd.read_csv(CONVERSATION_LOG_FILE)
        conv_messages = conv_df[conv_df['conversation_id'] == conversation_id]

        if len(conv_messages) == 0:
            raise HTTPException(status_code=404, detail="Conversation not found")

        # Extract key information
        beneficiary_name = conv_messages.iloc[0]['beneficiary_name']
        start_time = conv_messages.iloc[0]['timestamp']
        end_time = conv_messages.iloc[-1]['timestamp']
        mode = conv_messages.iloc[0]['mode']

        # Extract meals
        extracted_meals = []
        for _, row in conv_messages.iterrows():
            if row['extracted_data'] and str(row['extracted_data']) != 'nan':
                try:
                    extracted_meals.append(json.loads(row['extracted_data']))
                except:
                    pass

        # Generate summary with Gemini
        if gemini_model:
            summary_prompt = f"Summarize this nutrition conversation in 3-5 key bullet points:\n\n"
            for _, msg in conv_messages.iterrows():
                summary_prompt += f"{msg['role'].upper()}: {msg['message_text']}\n"

            summary_response = gemini_model.generate_content(summary_prompt)
            key_points = summary_response.text.split('\n')
        else:
            key_points = ["Conversation completed", f"Mode: {mode}", f"Messages: {len(conv_messages)}"]

        return {
            "conversation_id": conversation_id,
            "beneficiary_name": beneficiary_name,
            "start_time": start_time,
            "end_time": end_time,
            "total_messages": len(conv_messages),
            "mode": mode,
            "key_points": key_points,
            "extracted_meals": extracted_meals,
            "recommendations": []  # Can add recommendations based on extracted data
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/alerts")
def get_alerts(priority: Optional[str] = None):
    """Get proactive alerts"""
    try:
        alerts_file = 'alerts.csv'
        if not os.path.exists(alerts_file):
            return {"alerts": []}

        alerts_df = pd.read_csv(alerts_file)

        if priority:
            alerts_df = alerts_df[alerts_df['priority'] == priority]

        # Sort by priority and timestamp
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        alerts_df['priority_rank'] = alerts_df['priority'].map(priority_order)
        alerts_df = alerts_df.sort_values(['priority_rank', 'timestamp'], ascending=[True, False])

        return {"alerts": alerts_df.to_dict('records')}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/languages")
def get_supported_languages():
    """Get list of supported languages"""
    return {
        "supported_languages": SUPPORTED_LANGUAGES,
        "total_count": len(SUPPORTED_LANGUAGES)
    }

# Keep existing endpoints for compatibility
@app.get("/dashboard/stats")
def get_dashboard_stats():
    """Get aggregated statistics"""
    try:
        risk_by_age_raw = df_beneficiaries.groupby('age_group')['risk_category'].value_counts()
        risk_by_age = {}
        for (age, risk), count in risk_by_age_raw.items():
            if age not in risk_by_age:
                risk_by_age[age] = {}
            risk_by_age[age][risk] = int(count)

        stats = {
            'total_beneficiaries': len(df_beneficiaries),
            'high_risk_count': len(df_beneficiaries[df_beneficiaries['risk_category'] == 'High']),
            'medium_risk_count': len(df_beneficiaries[df_beneficiaries['risk_category'] == 'Medium']),
            'low_risk_count': len(df_beneficiaries[df_beneficiaries['risk_category'] == 'Low']),
            'avg_risk_score': round(df_beneficiaries['risk_score'].mean(), 1),
            'regions': df_beneficiaries['region'].unique().tolist(),
            'region_stats': df_beneficiaries.groupby('region').agg({
                'risk_score': 'mean',
                'beneficiary_id': 'count'
            }).round(1).to_dict(),
            'risk_by_age': risk_by_age
        }
        return stats

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/beneficiaries")
def get_beneficiaries(risk_category: Optional[str] = None, limit: int = 100):
    """Get beneficiary list"""
    try:
        filtered_df = df_beneficiaries
        if risk_category:
            filtered_df = df_beneficiaries[df_beneficiaries['risk_category'] == risk_category]

        return filtered_df.head(limit).to_dict('records')

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    print("[START] Starting NourishAI Voice Intelligence API...")
    print(f"   Gemini: {'[OK] Configured' if gemini_model else '[X] Not configured'}")
    print(f"   Google TTS: {'[OK] Available' if tts_client else '[X] Not configured'}")
    print(f"   Google STT: {'[OK] Available' if stt_client else '[X] Not configured'}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
