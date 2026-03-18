# -*- coding: utf-8 -*-
"""
SIMPLE ENGLISH-ONLY DEMO for NourishAI Voice Assistant
"""
import streamlit as st
import requests
from datetime import datetime
import streamlit.components.v1 as components

st.set_page_config(page_title="NourishAI Demo", layout="wide", page_icon="🎤")

API_URL = "http://localhost:8000"

# Simple CSS
st.markdown("""
<style>
    .main-header { font-size: 2.5rem; font-weight: bold; text-align: center; color: #667eea; margin-bottom: 1rem; }
    .chat-bot { background: #f0f2f6; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 4px solid #667eea; }
    .chat-user { background: #667eea; color: white; padding: 15px; border-radius: 10px; margin: 10px 0; text-align: right; }
</style>
""", unsafe_allow_html=True)

# Session state
if 'started' not in st.session_state:
    st.session_state.started = False
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'name' not in st.session_state:
    st.session_state.name = ""
if 'conv_id' not in st.session_state:
    st.session_state.conv_id = f"demo_{datetime.now().strftime('%Y%m%d%H%M%S')}"

st.markdown('<div class="main-header">🎤 NourishAI Voice Demo</div>', unsafe_allow_html=True)

# Check API
try:
    api_check = requests.get(f"{API_URL}/", timeout=3)
    if api_check.status_code == 200:
        st.success("✅ Backend connected")
    else:
        st.error("❌ Backend error")
        st.stop()
except:
    st.error("❌ Cannot connect to backend. Run: `python backend_voice.py`")
    st.stop()

# ===================== NOT STARTED - SHOW LOGIN =====================
if not st.session_state.started:
    st.markdown("### 👋 Welcome! Enter your name to start:")

    col1, col2 = st.columns([3, 1])
    with col1:
        name = st.text_input("Your name", placeholder="e.g., John")
    with col2:
        st.write("")
        st.write("")
        start_btn = st.button("🚀 START", use_container_width=True)

    if start_btn and name:
        st.session_state.name = name
        st.session_state.started = True

        # Generate greeting with audio
        greeting = f"Hello {name}! I'm NourishAI, your nutrition assistant. How can I help you today?"

        try:
            resp = requests.post(f"{API_URL}/text/chat", json={
                "text": f"[GREETING] {greeting}",
                "language": "en",
                "beneficiary_name": name,
                "conversation_id": st.session_state.conv_id,
                "return_audio": True
            }, timeout=20)

            if resp.status_code == 200:
                data = resp.json()
                st.session_state.messages.append({
                    'role': 'bot',
                    'text': greeting,
                    'audio': data.get('audio_base64')
                })
        except Exception as e:
            st.session_state.messages.append({
                'role': 'bot',
                'text': greeting,
                'audio': None
            })

        st.rerun()

# ===================== STARTED - SHOW CHAT =====================
else:
    st.markdown(f"### 👤 Chatting as: **{st.session_state.name}**")

    # Logout button
    if st.button("🚪 Logout"):
        st.session_state.started = False
        st.session_state.messages = []
        st.session_state.name = ""
        st.rerun()

    st.markdown("---")

    # ============ AUDIO PLAYER FOR LATEST BOT MESSAGE ============
    if st.session_state.messages:
        last_msg = st.session_state.messages[-1]
        if last_msg['role'] == 'bot' and last_msg.get('audio'):
            st.markdown("### 🔊 Click to hear response:")

            audio_html = f"""
            <div style="text-align: center; padding: 20px; background: #1e293b; border-radius: 15px; margin: 10px 0;">
                <button onclick="
                    document.getElementById('audio-player').play();
                    this.innerHTML='🔊 Playing...';
                    this.style.background='#059669';
                " style="
                    background: linear-gradient(135deg, #10b981, #059669);
                    color: white;
                    border: none;
                    padding: 25px 50px;
                    font-size: 28px;
                    border-radius: 50px;
                    cursor: pointer;
                    margin: 10px;
                    box-shadow: 0 5px 20px rgba(16,185,129,0.4);
                ">▶️ PLAY</button>

                <audio id="audio-player" controls style="display: block; width: 100%; max-width: 400px; margin: 15px auto;">
                    <source src="data:audio/mp3;base64,{last_msg['audio']}" type="audio/mp3">
                </audio>

                <script>
                document.getElementById('audio-player').onended = function() {{
                    localStorage.setItem('nourish_auto_record', 'true');
                }};
                </script>
            </div>
            """
            components.html(audio_html, height=200)

    st.markdown("---")

    # ============ VOICE RECORDER ============
    st.markdown("### 🎤 Speak or type your message:")

    recorder_html = """
    <div style="text-align: center; padding: 20px;">
        <button id="mic-btn" style="
            width: 100px; height: 100px; border-radius: 50%;
            background: linear-gradient(135deg, #667eea, #764ba2);
            border: none; cursor: pointer; font-size: 40px;
            box-shadow: 0 5px 20px rgba(102,126,234,0.4);
        ">🎤</button>

        <div id="status" style="margin: 15px 0; color: #666;">Click mic to speak</div>
        <div id="transcript" style="background: #f0f2f6; padding: 15px; border-radius: 10px; min-height: 50px; margin: 10px 0;">
            <em style="color: #999;">Your speech will appear here...</em>
        </div>
    </div>

    <script>
    (function() {
        const btn = document.getElementById('mic-btn');
        const status = document.getElementById('status');
        const transcript = document.getElementById('transcript');

        if (!('webkitSpeechRecognition' in window)) {
            status.innerHTML = '<span style="color:red;">Speech not supported. Use Chrome.</span>';
            return;
        }

        const recognition = new webkitSpeechRecognition();
        recognition.lang = 'en-US';
        recognition.continuous = false;
        recognition.interimResults = true;

        let isListening = false;

        btn.onclick = function() {
            if (isListening) {
                recognition.stop();
            } else {
                recognition.start();
            }
        };

        recognition.onstart = function() {
            isListening = true;
            btn.style.background = 'linear-gradient(135deg, #f093fb, #f5576c)';
            btn.innerHTML = '⏹️';
            status.innerHTML = '<span style="color:red; font-weight:bold;">🔴 LISTENING...</span>';
        };

        recognition.onresult = function(e) {
            let final = '';
            let interim = '';
            for (let i = 0; i < e.results.length; i++) {
                if (e.results[i].isFinal) {
                    final += e.results[i][0].transcript;
                } else {
                    interim += e.results[i][0].transcript;
                }
            }
            transcript.innerHTML = final + '<span style="color:#999;">' + interim + '</span>';
        };

        recognition.onend = function() {
            isListening = false;
            btn.style.background = 'linear-gradient(135deg, #667eea, #764ba2)';
            btn.innerHTML = '🎤';

            const text = transcript.innerText.trim();
            if (text && text !== 'Your speech will appear here...') {
                status.innerHTML = '<span style="color:green;">✅ Sending...</span>';
                window.parent.postMessage({type: 'streamlit:setComponentValue', value: text}, '*');
            } else {
                status.innerHTML = 'Click mic to speak';
            }
        };

        recognition.onerror = function(e) {
            status.innerHTML = '<span style="color:red;">Error: ' + e.error + '</span>';
            isListening = false;
            btn.innerHTML = '🎤';
        };

        // Auto-start check
        setInterval(function() {
            if (localStorage.getItem('nourish_auto_record') === 'true' && !isListening) {
                localStorage.removeItem('nourish_auto_record');
                status.innerHTML = '<span style="color:green;">🎤 Your turn! Starting mic...</span>';
                setTimeout(function() { btn.click(); }, 500);
            }
        }, 500);
    })();
    </script>
    """
    voice_result = components.html(recorder_html, height=250)

    # Text input fallback
    col1, col2 = st.columns([4, 1])
    with col1:
        text_input = st.text_input("Or type here:", placeholder="Type your message...", label_visibility="collapsed")
    with col2:
        send_btn = st.button("📤 Send")

    # Process input
    user_message = None
    if send_btn and text_input:
        user_message = text_input
    elif voice_result and isinstance(voice_result, str) and voice_result.strip():
        user_message = voice_result

    if user_message:
        # Add user message
        st.session_state.messages.append({'role': 'user', 'text': user_message})

        # Get bot response
        with st.spinner("🤖 Thinking..."):
            try:
                resp = requests.post(f"{API_URL}/text/chat", json={
                    "text": user_message,
                    "language": "en",
                    "beneficiary_name": st.session_state.name,
                    "conversation_id": st.session_state.conv_id,
                    "return_audio": True
                }, timeout=30)

                if resp.status_code == 200:
                    data = resp.json()
                    st.session_state.messages.append({
                        'role': 'bot',
                        'text': data['text'],
                        'audio': data.get('audio_base64')
                    })
            except Exception as e:
                st.error(f"Error: {e}")

        st.rerun()

    # ============ CHAT HISTORY ============
    st.markdown("---")
    st.markdown("### 💬 Conversation:")

    for msg in st.session_state.messages:
        if msg['role'] == 'user':
            st.markdown(f'<div class="chat-user"><strong>You:</strong> {msg["text"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bot"><strong>🤖 NourishAI:</strong> {msg["text"]}</div>', unsafe_allow_html=True)
