# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import plotly.express as px
import requests
from datetime import datetime
import streamlit.components.v1 as components
import json
import time

st.set_page_config(
    page_title="NourishAI Voice Assistant",
    layout="wide",
    page_icon="🎤",
    initial_sidebar_state="expanded"
)

API_URL = "http://localhost:8000"

LANGUAGES = {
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

SPEECH_LANG_CODES = {
    'en': 'en-IN', 'hi': 'hi-IN', 'ta': 'ta-IN', 'te': 'te-IN',
    'kn': 'kn-IN', 'ml': 'ml-IN', 'mr': 'mr-IN', 'bn': 'bn-IN',
    'gu': 'gu-IN', 'pa': 'pa-IN', 'or': 'or-IN', 'as': 'as-IN', 'ur': 'ur-PK'
}

# Welcome greetings in all languages
WELCOME_GREETINGS = {
    'en': "Hello! Nice to meet you! I'm NourishAI, your personal nutrition assistant. I can help you track your meals, give nutrition advice, and answer your health questions.",
    'hi': "नमस्ते! आपसे मिलकर खुशी हुई! मैं NourishAI हूँ, आपका व्यक्तिगत पोषण सहायक। मैं आपके भोजन को ट्रैक करने, पोषण सलाह देने और स्वास्थ्य प्रश्नों का उत्तर देने में मदद कर सकता हूँ।",
    'ta': "வணக்கம்! உங்களைச் சந்திப்பதில் மகிழ்ச்சி! நான் NourishAI, உங்கள் தனிப்பட்ட ஊட்டச்சத்து உதவியாளர். உங்கள் உணவைக் கண்காணிக்கவும், ஊட்டச்சத்து ஆலோசனை வழங்கவும், உங்கள் சுகாதார கேள்விகளுக்கு பதிலளிக்கவும் என்னால் உதவ முடியும்.",
    'te': "హలో! మిమ్మల్ని కలవడం ఆనందంగా ఉంది! నేను NourishAI, మీ వ్యక్తిగత పోషకాహార సహాయకుడిని. మీ భోజనాన్ని ట్రాక్ చేయడానికి, పోషకాహార సలహా ఇవ్వడానికి మరియు మీ ఆరోగ్య ప్రశ్నలకు సమాధానం ఇవ్వడానికి నేను మీకు సహాయం చేయగలను.",
    'kn': "ಹಲೋ! ನಿಮ್ಮನ್ನು ಭೇಟಿಯಾಗಲು ಸಂತೋಷವಾಗಿದೆ! ನಾನು NourishAI, ನಿಮ್ಮ ವೈಯಕ್ತಿಕ ಪೋಷಣೆ ಸಹಾಯಕ. ನಿಮ್ಮ ಊಟವನ್ನು ಟ್ರ್ಯಾಕ್ ಮಾಡಲು, ಪೋಷಣೆ ಸಲಹೆ ನೀಡಲು ಮತ್ತು ನಿಮ್ಮ ಆರೋಗ್ಯ ಪ್ರಶ್ನೆಗಳಿಗೆ ಉತ್ತರಿಸಲು ನಾನು ನಿಮಗೆ ಸಹಾಯ ಮಾಡಬಲ್ಲೆ.",
    'ml': "ഹലോ! നിങ്ങളെ കണ്ടതിൽ സന്തോഷം! ഞാൻ NourishAI ആണ്, നിങ്ങളുടെ വ്യക്തിഗത പോഷകാഹാര സഹായി. നിങ്ങളുടെ ഭക്ഷണം ട്രാക്ക് ചെയ്യാനും പോഷകാഹാര ഉപദേശം നൽകാനും നിങ്ങളുടെ ആരോഗ്യ ചോദ്യങ്ങൾക്ക് ഉത്തരം നൽകാനും എനിക്ക് നിങ്ങളെ സഹായിക്കാൻ കഴിയും.",
    'mr': "नमस्कार! तुम्हाला भेटून आनंद झाला! मी NourishAI आहे, तुमचा वैयक्तिक पोषण सहाय्यक. मी तुमचे जेवण ट्रॅक करण्यात, पोषण सल्ला देण्यात आणि तुमच्या आरोग्य प्रश्नांची उत्तरे देण्यात मदत करू शकतो.",
    'bn': "হ্যালো! আপনার সাথে দেখা করে ভালো লাগলো! আমি NourishAI, আপনার ব্যক্তিগত পুষ্টি সহায়ক। আমি আপনার খাবার ট্র্যাক করতে, পুষ্টি পরামর্শ দিতে এবং আপনার স্বাস্থ্য প্রশ্নের উত্তর দিতে সাহায্য করতে পারি।",
    'gu': "હેલો! તમને મળીને આનંદ થયો! હું NourishAI છું, તમારો વ્યક્તિગત પોષણ સહાયક. હું તમારા ભોજનને ટ્રેક કરવામાં, પોષણ સલાહ આપવામાં અને તમારા સ્વાસ્થ્ય પ્રશ્નોના જવાબ આપવામાં મદદ કરી શકું છું.",
    'pa': "ਹੈਲੋ! ਤੁਹਾਨੂੰ ਮਿਲ ਕੇ ਖੁਸ਼ੀ ਹੋਈ! ਮੈਂ NourishAI ਹਾਂ, ਤੁਹਾਡਾ ਨਿੱਜੀ ਪੋਸ਼ਣ ਸਹਾਇਕ। ਮੈਂ ਤੁਹਾਡੇ ਭੋਜਨ ਨੂੰ ਟ੍ਰੈਕ ਕਰਨ, ਪੋਸ਼ਣ ਸਲਾਹ ਦੇਣ ਅਤੇ ਤੁਹਾਡੇ ਸਿਹਤ ਸਵਾਲਾਂ ਦੇ ਜਵਾਬ ਦੇਣ ਵਿੱਚ ਮਦਦ ਕਰ ਸਕਦਾ ਹਾਂ।",
    'or': "ହେଲୋ! ଆପଣଙ୍କୁ ଭେଟି ଖୁସି ଲାଗିଲା! ମୁଁ NourishAI, ଆପଣଙ୍କର ବ୍ୟକ୍ତିଗତ ପୋଷଣ ସହାୟକ। ମୁଁ ଆପଣଙ୍କ ଖାଦ୍ୟ ଟ୍ରାକ୍ କରିବାରେ, ପୋଷଣ ପରାମର୍ଶ ଦେବାରେ ଏବଂ ଆପଣଙ୍କ ସ୍ୱାସ୍ଥ୍ୟ ପ୍ରଶ୍ନର ଉତ୍ତର ଦେବାରେ ସାହାଯ୍ୟ କରିପାରିବି।",
    'as': "নমস্কাৰ! আপোনাক লগ পাই ভাল লাগিল! মই NourishAI, আপোনাৰ ব্যক্তিগত পুষ্টি সহায়ক। মই আপোনাৰ খাদ্য ট্ৰেক কৰাত, পুষ্টি পৰামৰ্শ দিয়াত আৰু আপোনাৰ স্বাস্থ্য প্ৰশ্নৰ উত্তৰ দিয়াত সহায় কৰিব পাৰো।",
    'ur': "ہیلو! آپ سے مل کر خوشی ہوئی! میں NourishAI ہوں، آپ کا ذاتی غذائیت کا معاون۔ میں آپ کے کھانے کو ٹریک کرنے، غذائیت کا مشورہ دینے اور آپ کے صحت کے سوالات کے جوابات دینے میں مدد کر سکتا ہوں۔"
}

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 1rem;
    }

    .user-message {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 15px;
        border-radius: 15px 15px 5px 15px;
        margin: 10px 0;
        max-width: 70%;
        float: right;
        clear: both;
    }

    .bot-message {
        background: #f0f2f6;
        color: #333;
        padding: 15px;
        border-radius: 15px 15px 15px 5px;
        margin: 10px 0;
        max-width: 70%;
        float: left;
        clear: both;
        border-left: 4px solid #667eea;
    }

    .status-active {
        color: #00cc00;
        font-weight: bold;
    }

    .language-selector {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
        padding: 15px;
        border-radius: 10px;
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

# Session state initialization
if 'authenticated' not in st.session_state:
    st.session_state.authenticated = False
if 'beneficiary_name' not in st.session_state:
    st.session_state.beneficiary_name = None
if 'conversation_id' not in st.session_state:
    st.session_state.conversation_id = f"conv_{datetime.now().strftime('%Y%m%d%H%M%S')}"
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'language' not in st.session_state:
    st.session_state.language = 'en'
if 'beneficiary_data' not in st.session_state:
    st.session_state.beneficiary_data = None
if 'play_greeting' not in st.session_state:
    st.session_state.play_greeting = False
if 'greeting_audio' not in st.session_state:
    st.session_state.greeting_audio = None

# Helper functions
@st.cache_data(ttl=30)
def get_api_status():
    try:
        response = requests.get(f"{API_URL}/", timeout=3)
        return response.json()
    except:
        return None

def voice_recorder_component(language_code='en-IN', key="recorder"):
    """Continuous voice recorder with auto-send and keyboard support"""
    html_code = f"""
    <div style="text-align: center; padding: 20px;">
        <div style="color: #666; font-size: 14px; margin-bottom: 10px;">
            💡 <strong>Tip:</strong> Press <kbd>SPACEBAR</kbd> or click microphone to speak
        </div>
        <button id="voiceBtn_{key}" style="
            width: 120px;
            height: 120px;
            border-radius: 50%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            border: none;
            cursor: pointer;
            font-size: 50px;
            box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
            transition: all 0.3s;
        ">🎤</button>

        <div id="waveform_{key}" style="display: none; margin: 15px 0;">
            <div style="display: flex; justify-content: center; gap: 4px; height: 40px; align-items: center;">
                <div style="width: 4px; background: #667eea; animation: wave 0.6s ease-in-out infinite;"></div>
                <div style="width: 4px; background: #667eea; animation: wave 0.6s ease-in-out 0.1s infinite;"></div>
                <div style="width: 4px; background: #764ba2; animation: wave 0.6s ease-in-out 0.2s infinite;"></div>
                <div style="width: 4px; background: #764ba2; animation: wave 0.6s ease-in-out 0.3s infinite;"></div>
                <div style="width: 4px; background: #667eea; animation: wave 0.6s ease-in-out 0.4s infinite;"></div>
            </div>
        </div>

        <div id="transcript_{key}" style="
            min-height: 60px;
            background: #f0f2f6;
            padding: 15px;
            border-radius: 10px;
            margin: 15px 0;
            font-size: 16px;
        ">
            <em style="color: #999;">Click microphone to speak...</em>
        </div>

        <div id="status_{key}" style="color: #666; font-size: 14px;">Ready</div>
    </div>

    <style>
        @keyframes wave {{
            0%, 100% {{ height: 10px; }}
            50% {{ height: 30px; }}
        }}

        #voiceBtn_{key}:hover {{
            transform: scale(1.05);
            box-shadow: 0 12px 25px rgba(102, 126, 234, 0.6);
        }}

        #voiceBtn_{key}.recording {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            animation: pulse 1s infinite;
        }}

        @keyframes pulse {{
            0%, 100% {{ transform: scale(1); }}
            50% {{ transform: scale(1.08); }}
        }}
    </style>

    <script>
    (function() {{
        const button = document.getElementById('voiceBtn_{key}');
        const transcript = document.getElementById('transcript_{key}');
        const status = document.getElementById('status_{key}');
        const waveform = document.getElementById('waveform_{key}');

        if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {{
            status.innerHTML = '<span style="color: red;">⚠️ Speech not supported. Use Chrome/Edge</span>';
            button.disabled = true;
            return;
        }}

        const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
        const recognition = new SpeechRecognition();

        recognition.lang = '{language_code}';
        recognition.continuous = true;
        recognition.interimResults = true;

        let isListening = false;
        let finalTranscript = '';

        button.addEventListener('click', () => {{
            if (isListening) {{
                recognition.stop();
            }} else {{
                finalTranscript = '';
                recognition.start();
            }}
        }});

        recognition.onstart = () => {{
            isListening = true;
            button.classList.add('recording');
            button.textContent = '⏹️';
            status.innerHTML = '<span style="color: red; font-weight: bold;">🔴 LISTENING - Speak now...</span>';
            waveform.style.display = 'block';
            transcript.style.background = 'linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%)';
        }};

        recognition.onresult = (event) => {{
            let interimTranscript = '';

            for (let i = event.resultIndex; i < event.results.length; i++) {{
                const transcriptPart = event.results[i][0].transcript;
                if (event.results[i].isFinal) {{
                    finalTranscript += transcriptPart + ' ';
                }} else {{
                    interimTranscript += transcriptPart;
                }}
            }}

            const displayText = finalTranscript + '<span style="color: #999; font-style: italic;">' + interimTranscript + '</span>';
            transcript.innerHTML = displayText || '<em style="color: #999;">Listening...</em>';
        }};

        recognition.onend = () => {{
            isListening = false;
            button.classList.remove('recording');
            button.textContent = '🎤';
            waveform.style.display = 'none';
            transcript.style.background = '#f0f2f6';

            if (finalTranscript.trim()) {{
                status.innerHTML = '<span style="color: green; font-weight: bold;">✅ Processing...</span>';
                transcript.innerHTML = '<strong>' + finalTranscript.trim() + '</strong>';

                // Send to Streamlit
                window.parent.postMessage({{
                    type: 'streamlit:setComponentValue',
                    value: finalTranscript.trim()
                }}, '*');

                // Auto-submit after 1 second
                setTimeout(() => {{
                    const submitBtn = window.parent.document.querySelector('button[kind="primary"]');
                    if (submitBtn) submitBtn.click();
                }}, 1000);
            }} else {{
                status.innerHTML = '<span style="color: orange;">No speech detected. Try again.</span>';
                transcript.innerHTML = '<em style="color: #999;">Click microphone to speak...</em>';
            }}
        }};

        recognition.onerror = (event) => {{
            status.innerHTML = '<span style="color: red;">❌ Error: ' + event.error + '</span>';
            isListening = false;
            button.classList.remove('recording');
            button.textContent = '🎤';
            waveform.style.display = 'none';
        }};

        // Keyboard shortcut: Spacebar to toggle recording
        document.addEventListener('keydown', (event) => {{
            if (event.code === 'Space' && event.target.tagName !== 'INPUT' && event.target.tagName !== 'TEXTAREA') {{
                event.preventDefault();
                button.click();
            }}
        }});

        // CONTINUOUS CONVERSATION: Poll localStorage for auto-start signal
        setInterval(() => {{
            try {{
                const autoStart = localStorage.getItem('nourish_auto_record');
                if (autoStart === 'true' && !isListening) {{
                    console.log('[NourishAI] Auto-starting microphone for continuous conversation...');
                    localStorage.removeItem('nourish_auto_record');

                    // Visual feedback
                    status.innerHTML = '<span style="color: #10b981; font-weight: bold;">🎤 Your turn! Starting mic...</span>';

                    // Auto-start recording after brief delay
                    setTimeout(() => {{
                        if (!isListening) {{
                            button.click();
                        }}
                    }}, 300);
                }}
            }} catch(e) {{
                // localStorage not available
            }}
        }}, 500);

        // Also listen for postMessage (backup method)
        window.addEventListener('message', (event) => {{
            if (event.data === 'auto_start_recording' || event.data?.type === 'auto_start_recording') {{
                if (!isListening) {{
                    button.click();
                }}
            }}
        }});
    }})();
    </script>
    """
    return components.html(html_code, height=370)

# Header
st.markdown('<div class="main-header">🎤 NourishAI Voice Assistant</div>', unsafe_allow_html=True)

# API Status
api_status = get_api_status()
if not api_status:
    st.error("⚠️ Cannot connect to API. Please start the backend server:\n\n`python backend_voice.py`")
    st.stop()

col1, col2, col3 = st.columns(3)
with col1:
    status = "🟢 Active" if api_status.get('status', {}).get('gemini') == 'available' else "🔴 Inactive"
    st.markdown(f"**Gemini AI:** {status}")
with col2:
    status = "🟢 Active" if api_status.get('status', {}).get('google_tts') == 'available' else "🔴 Inactive"
    st.markdown(f"**Voice Output:** {status}")
with col3:
    status = "🟢 Active" if api_status.get('status', {}).get('google_stt') == 'available' else "🔴 Inactive"
    st.markdown(f"**Voice Input:** {status}")

st.markdown("---")

# Sidebar
with st.sidebar:
    st.markdown("### 👤 Beneficiary Profile")

    if not st.session_state.authenticated:
        st.info("**Please authenticate to start:**")

        # Language selection FIRST (before name input)
        st.markdown("#### 🌍 Select Your Language")
        selected_lang_display = st.selectbox(
            "Language / भाषा चुनें",
            list(LANGUAGES.values()),
            index=list(LANGUAGES.values()).index(LANGUAGES[st.session_state.language]),
            key="auth_language_selector"
        )
        new_lang = [k for k, v in LANGUAGES.items() if v == selected_lang_display][0]
        if new_lang != st.session_state.language:
            st.session_state.language = new_lang
            st.rerun()

        st.markdown("---")

        name_input = st.text_input("Enter your name", placeholder="e.g., Priya, Aarav")

        if st.button("🚀 Start Conversation", use_container_width=True):
            if name_input:
                with st.spinner("Authenticating..."):
                    try:
                        response = requests.post(
                            f"{API_URL}/auth/beneficiary",
                            json={"name": name_input, "language": st.session_state.language}
                        )

                        if response.status_code == 200:
                            data = response.json()
                            st.session_state.authenticated = True
                            st.session_state.beneficiary_name = name_input
                            st.session_state.beneficiary_data = data.get('beneficiary_data', {})

                            # Get personalized greeting WITH audio from backend
                            welcome_message = WELCOME_GREETINGS.get(st.session_state.language, WELCOME_GREETINGS['en'])

                            # Generate TTS audio for greeting
                            try:
                                tts_response = requests.post(
                                    f"{API_URL}/text/chat",
                                    json={
                                        "text": f"[GREETING] {welcome_message}",
                                        "language": st.session_state.language,
                                        "beneficiary_name": name_input,
                                        "conversation_id": st.session_state.conversation_id,
                                        "return_audio": True
                                    },
                                    timeout=15
                                )
                                if tts_response.status_code == 200:
                                    tts_data = tts_response.json()
                                    greeting_audio = tts_data.get('audio_base64')
                                else:
                                    greeting_audio = None
                            except:
                                greeting_audio = None

                            st.session_state.messages.append({
                                'role': 'assistant',
                                'content': welcome_message,
                                'timestamp': datetime.now().isoformat(),
                                'audio_base64': greeting_audio  # Include audio!
                            })

                            # Set flag to auto-play greeting audio
                            st.session_state.play_greeting = True
                            st.session_state.greeting_audio = greeting_audio

                            st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
            else:
                st.warning("Please enter your name")

    else:
        st.success(f"✅ **{st.session_state.beneficiary_name}**")

        if st.session_state.beneficiary_data:
            ben = st.session_state.beneficiary_data

            st.markdown(f"""
            **Age:** {ben.get('age_group', 'N/A')}
            **Region:** {ben.get('region', 'N/A')}
            **Risk:** {ben.get('risk_category', 'N/A')} ({ben.get('risk_score', 'N/A')}/100)
            **Meals/Day:** {ben.get('meals_per_day', 'N/A')}
            **Food Diversity:** {ben.get('food_diversity_score', 'N/A')}/7
            """)

        st.markdown("---")

        if st.button("🔄 New Conversation", use_container_width=True):
            st.session_state.conversation_id = f"conv_{datetime.now().strftime('%Y%m%d%H%M%S')}"
            st.session_state.messages = []
            st.success("New conversation started!")
            st.rerun()

        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.authenticated = False
            st.session_state.beneficiary_data = None
            st.session_state.beneficiary_name = None
            st.session_state.messages = []
            st.rerun()

# Main interface
if not st.session_state.authenticated:
    st.info("👈 **Please enter your name in the sidebar to start the conversation**")

    st.markdown("""
    ## 🎙️ Welcome to NourishAI Voice Assistant

    **This is a continuous conversational AI that:**
    - 🗣️ Speaks and listens in 13 Indian languages
    - 🎤 Has natural back-and-forth conversations
    - 🍽️ Tracks your meals and nutrition
    - 💡 Gives personalized health advice
    - 📊 Monitors your health status

    **Get started by entering your name!**
    """)

else:
    # Welcome banner (shows once on login)
    if st.session_state.play_greeting:
        st.markdown(f"""
        <div style="text-align: center; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    padding: 20px; border-radius: 15px; margin-bottom: 20px;">
            <h2 style="color: white; margin: 0;">🎉 Welcome to NourishAI, {st.session_state.beneficiary_name}!</h2>
            <p style="color: rgba(255,255,255,0.9); margin: 10px 0;">Speaking in: <strong>{LANGUAGES[st.session_state.language]}</strong></p>
            <p style="color: rgba(255,255,255,0.8); font-size: 14px;">👇 Click the PLAY button below to hear your greeting!</p>
        </div>
        """, unsafe_allow_html=True)
        st.session_state.play_greeting = False

    # Show current language badge
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
                padding: 10px 20px; border-radius: 10px; display: inline-block; margin-bottom: 15px;">
        🌍 <strong>Language:</strong> {LANGUAGES[st.session_state.language]}
        <span style="color: #666; font-size: 12px;">(Change in sidebar → Logout → Re-login)</span>
    </div>
    """, unsafe_allow_html=True)

    # Voice interface
    st.markdown("### 🎤 Speak to NourishAI")

    # CONVERSATION FLOW INDICATOR - shows the current state
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
                padding: 15px 20px; border-radius: 12px; margin: 10px 0;'>
        <div style='display: flex; justify-content: space-around; align-items: center; color: white;'>
            <div style='text-align: center; opacity: 0.5;' id='flow-you'>
                <div style='font-size: 24px;'>🎤</div>
                <div style='font-size: 12px;'>You Speak</div>
            </div>
            <div style='font-size: 20px; color: #64748b;'>→</div>
            <div style='text-align: center; opacity: 0.5;' id='flow-process'>
                <div style='font-size: 24px;'>🤖</div>
                <div style='font-size: 12px;'>AI Thinks</div>
            </div>
            <div style='font-size: 20px; color: #64748b;'>→</div>
            <div style='text-align: center; opacity: 0.5;' id='flow-bot'>
                <div style='font-size: 24px;'>🔊</div>
                <div style='font-size: 12px;'>Bot Speaks</div>
            </div>
            <div style='font-size: 20px; color: #64748b;'>→</div>
            <div style='text-align: center; opacity: 1; color: #10b981;' id='flow-repeat'>
                <div style='font-size: 24px;'>🔄</div>
                <div style='font-size: 12px;'>Repeat!</div>
            </div>
        </div>
        <div style='text-align: center; margin-top: 10px; color: #94a3b8; font-size: 13px;'>
            <strong>Continuous Conversation Mode</strong> - Bot will auto-start mic after speaking!
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Show ready state
    if len(st.session_state.messages) > 0 and st.session_state.messages[-1]['role'] == 'assistant':
        st.markdown("""
        <div style='background: linear-gradient(135deg, #10b981 0%, #059669 100%);
                    color: white; padding: 12px; border-radius: 10px; margin: 10px 0;
                    text-align: center;'>
            <strong>🎤 YOUR TURN!</strong> Click microphone or press SPACEBAR to respond
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info(f"**Speaking in:** {LANGUAGES[st.session_state.language]} | Start by clicking the microphone!")

    # Voice recorder
    voice_input = voice_recorder_component(
        language_code=SPEECH_LANG_CODES.get(st.session_state.language, 'en-IN'),
        key="main_recorder"
    )

    # TEXT INPUT FALLBACK - if voice isn't working
    st.markdown("---")
    st.markdown("#### ⌨️ Or type your message:")
    col_input, col_btn = st.columns([4, 1])
    with col_input:
        text_input = st.text_input("Type here", placeholder="e.g., I had rice and dal for breakfast...", key="text_input_field", label_visibility="collapsed")
    with col_btn:
        send_btn = st.button("📤 Send", use_container_width=True)

    # Handle text input
    if send_btn and text_input:
        voice_input = text_input  # Use text input as voice_input

    # Process voice input if received
    if voice_input and isinstance(voice_input, str) and voice_input.strip():
        with st.spinner("🤖 AI is thinking..."):
            try:
                response = requests.post(
                    f"{API_URL}/text/chat",
                    json={
                        "text": voice_input,
                        "language": st.session_state.language,
                        "beneficiary_name": st.session_state.beneficiary_name,
                        "conversation_id": st.session_state.conversation_id,
                        "return_audio": True  # Request audio response
                    },
                    timeout=30  # 30 second timeout
                )

                if response.status_code == 200:
                    data = response.json()

                    # Add messages
                    st.session_state.messages.append({
                        'role': 'user',
                        'content': voice_input,
                        'timestamp': datetime.now().isoformat()
                    })

                    st.session_state.messages.append({
                        'role': 'assistant',
                        'content': data['text'],
                        'timestamp': datetime.now().isoformat(),
                        'suggestions': data.get('suggestions', []),
                        'extracted_data': data.get('extracted_data'),
                        'audio_base64': data.get('audio_base64')  # Store audio
                    })

                    st.rerun()
                else:
                    st.error(f"❌ Server error ({response.status_code}). Please try again.")

            except requests.exceptions.Timeout:
                st.error("⏱️ Request timed out. The server is taking too long. Please try again.")
            except requests.exceptions.ConnectionError:
                st.error("🔌 Cannot connect to server. Please check if backend is running.")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")

    # ==================== AUDIO PLAYER FOR BOT RESPONSES ====================
    # This plays greeting audio AND all subsequent response audio
    if len(st.session_state.messages) > 0:
        latest_msg = st.session_state.messages[-1]
        if latest_msg['role'] == 'assistant' and latest_msg.get('audio_base64'):
            is_greeting = len(st.session_state.messages) == 1  # First message = greeting

            # Prominent audio player with BIG play button
            audio_html = f"""
            <div style="text-align: center; margin: 20px 0; padding: 25px;
                        background: linear-gradient(135deg, #1e293b 0%, #334155 100%);
                        border-radius: 20px; border: 3px solid #10b981;">

                <div id="bot-speaking-indicator" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                            color: white; padding: 20px; border-radius: 15px; margin-bottom: 15px;">
                    <div style="font-size: 40px; margin-bottom: 10px;">{'🎉' if is_greeting else '🔊'}</div>
                    <strong style="font-size: 18px;">{'Welcome! Click below to hear your greeting!' if is_greeting else 'NourishAI Response Ready'}</strong>
                </div>

                <!-- VERY BIG PLAY BUTTON -->
                <button id="manual-play-btn" onclick="
                    document.getElementById('bot-audio-response').play();
                    this.style.display='none';
                    document.getElementById('bot-speaking-indicator').innerHTML='<div style=\\'font-size: 40px;\\'>🔊</div><strong style=\\'font-size: 18px;\\'>Playing...</strong>';
                " style="
                    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
                    color: white;
                    border: none;
                    padding: 30px 60px;
                    font-size: 32px;
                    border-radius: 60px;
                    cursor: pointer;
                    margin: 20px 0;
                    box-shadow: 0 8px 30px rgba(16, 185, 129, 0.5);
                    animation: bigPulse 1.5s infinite;
                    display: block;
                    width: 100%;
                    max-width: 400px;
                    margin-left: auto;
                    margin-right: auto;
                ">▶️ {'PLAY GREETING' if is_greeting else 'PLAY RESPONSE'}</button>

                <audio id="bot-audio-response" controls style="width: 100%; max-width: 400px; margin-top: 15px; height: 50px;">
                    <source src="data:audio/mp3;base64,{latest_msg['audio_base64']}" type="audio/mp3">
                </audio>

                <div style="color: #94a3b8; font-size: 13px; margin-top: 10px;">
                    After audio plays, microphone will start automatically for your response
                </div>
            </div>

            <style>
            @keyframes bigPulse {{
                0%, 100% {{ transform: scale(1); box-shadow: 0 8px 30px rgba(16, 185, 129, 0.5); }}
                50% {{ transform: scale(1.05); box-shadow: 0 12px 40px rgba(16, 185, 129, 0.7); }}
            }}
            </style>

            <script>
            (function() {{
                const audio = document.getElementById('bot-audio-response');
                const indicator = document.getElementById('bot-speaking-indicator');
                const playBtn = document.getElementById('manual-play-btn');

                // When audio starts playing
                audio.addEventListener('play', function() {{
                    if (playBtn) playBtn.style.display = 'none';
                    indicator.innerHTML = '<div style="font-size: 40px;">🔊</div><strong style="font-size: 18px;">NourishAI is speaking...</strong>';
                    indicator.style.background = 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)';
                }});

                // When audio ends - trigger microphone auto-start
                audio.addEventListener('ended', function() {{
                    console.log('[NourishAI] Audio ended, triggering mic auto-start...');

                    // Update indicator
                    indicator.style.background = 'linear-gradient(135deg, #10b981 0%, #059669 100%)';
                    indicator.innerHTML = '<div style="font-size: 40px;">🎤</div><strong style="font-size: 18px;">Your turn! Mic starting...</strong>';

                    // Signal voice recorder via localStorage
                    try {{
                        localStorage.setItem('nourish_auto_record', 'true');
                        console.log('[NourishAI] Auto-record flag set');
                    }} catch(e) {{
                        console.error('[NourishAI] localStorage error:', e);
                    }}

                    // Update after delay
                    setTimeout(function() {{
                        indicator.innerHTML = '<div style="font-size: 40px;">🎤</div><strong style="font-size: 18px;">Listening...</strong>';
                    }}, 2000);
                }});

                // Try auto-play (usually blocked by browsers)
                audio.play().catch(function(e) {{
                    console.log('[NourishAI] Autoplay blocked, user must click play');
                    if (playBtn) {{
                        playBtn.style.display = 'block';
                    }}
                }});
            }})();
            </script>
            """
            st.markdown(audio_html, unsafe_allow_html=True)
        elif latest_msg['role'] == 'assistant' and not latest_msg.get('audio_base64'):
            # Audio failed to generate - show text-only with warning
            st.warning("⚠️ Voice response unavailable. Text response shown below.")

    # Conversation history
    st.markdown("---")
    st.markdown("### 💬 Conversation History")

    if len(st.session_state.messages) == 0:
        st.info("No messages yet. Start by speaking to NourishAI!")
    else:
        # Display messages
        for i, msg in enumerate(st.session_state.messages):
            if msg['role'] == 'user':
                st.markdown(f"""
                <div class="user-message">
                    <strong>You:</strong><br>{msg['content']}
                </div>
                <div style="clear: both;"></div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class="bot-message">
                    <strong>🤖 NourishAI:</strong><br>{msg['content']}
                </div>
                <div style="clear: both;"></div>
                """, unsafe_allow_html=True)

                # Show quick replies
                if 'suggestions' in msg and msg['suggestions']:
                    cols = st.columns(len(msg['suggestions']))
                    for idx, suggestion in enumerate(msg['suggestions']):
                        with cols[idx]:
                            if st.button(f"💬 {suggestion}", key=f"suggest_{i}_{idx}"):
                                # Send suggestion as message
                                st.session_state.temp_message = suggestion
                                st.rerun()

                # Show extracted data
                if 'extracted_data' in msg and msg['extracted_data']:
                    with st.expander("📊 View extracted meal data"):
                        st.json(msg['extracted_data'])

        st.markdown(f"<div style='text-align: center; color: #999; padding: 20px;'>Total messages: {len(st.session_state.messages)}</div>", unsafe_allow_html=True)
