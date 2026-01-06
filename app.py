import streamlit as st
import sys
import threading
import queue
import time
from datetime import datetime
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Nexus AI - Voice Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize availability flags
SPEECH_RECOGNITION_AVAILABLE = False
TTS_AVAILABLE = False

# Try to import speech recognition with fallback
try:
    import speech_recognition as sr

    SPEECH_RECOGNITION_AVAILABLE = True
except Exception as e:
    SPEECH_RECOGNITION_AVAILABLE = False

# Try to import text-to-speech with fallback
try:
    import pyttsx3

    TTS_AVAILABLE = True
except Exception as e:
    TTS_AVAILABLE = False

# Custom CSS for modern dark theme
st.markdown("""
<style>
    /* Main theme variables */
    :root {
        --bg-primary: #0a0a0a;
        --bg-secondary: #111111;
        --bg-card: #1a1a1a;
        --bg-input: #222222;
        --primary: #ffffff;
        --secondary: #b3b3b3;
        --accent-pink: #ff2a6d;
        --accent-purple: #9d4edd;
        --accent-cyan: #05d9e8;
        --gradient-pink-purple: linear-gradient(135deg, #ff2a6d 0%, #9d4edd 100%);
        --gradient-dark: linear-gradient(135deg, #1a1a1a 0%, #111111 100%);
    }

    /* Reset and base styles */
    .stApp {
        background: var(--bg-primary);
        color: var(--primary);
    }

    /* Remove default Streamlit padding */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        background: var(--gradient-pink-purple);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
        margin-bottom: 1rem;
    }

    /* Cards */
    .card {
        background: var(--bg-card);
        border-radius: 16px;
        padding: 24px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        margin-bottom: 20px;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 32px rgba(255, 42, 109, 0.1);
    }

    /* Buttons */
    .stButton > button {
        background: var(--gradient-pink-purple);
        color: white !important;
        border: none;
        border-radius: 12px;
        padding: 14px 28px;
        font-weight: 600;
        font-size: 14px;
        transition: all 0.3s ease;
        width: 100%;
        position: relative;
        overflow: hidden;
    }

    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(255, 42, 109, 0.3);
    }

    .stButton > button:after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
        transform: translateX(-100%);
    }

    .stButton > button:hover:after {
        animation: shine 1.5s ease;
    }

    @keyframes shine {
        100% { transform: translateX(100%); }
    }

    /* Voice button animation */
    .voice-btn-active {
        animation: pulse 2s infinite;
        box-shadow: 0 0 0 0 rgba(255, 42, 109, 0.7);
    }

    @keyframes pulse {
        0% {
            box-shadow: 0 0 0 0 rgba(255, 42, 109, 0.7);
        }
        70% {
            box-shadow: 0 0 0 10px rgba(255, 42, 109, 0);
        }
        100% {
            box-shadow: 0 0 0 0 rgba(255, 42, 109, 0);
        }
    }

    /* Chat bubbles */
    .message-container {
        display: flex;
        margin-bottom: 16px;
        animation: slideIn 0.3s ease;
    }

    @keyframes slideIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .user-message {
        flex-direction: row-reverse;
        text-align: right;
    }

    .assistant-message {
        flex-direction: row;
        text-align: left;
    }

    .message-bubble {
        max-width: 70%;
        padding: 16px 20px;
        border-radius: 20px;
        position: relative;
        backdrop-filter: blur(10px);
    }

    .user-bubble {
        background: var(--gradient-pink-purple);
        border-radius: 20px 20px 4px 20px;
        color: white;
        box-shadow: 0 4px 15px rgba(255, 42, 109, 0.2);
    }

    .assistant-bubble {
        background: var(--bg-input);
        border: 1px solid rgba(157, 78, 221, 0.2);
        border-radius: 20px 20px 20px 4px;
        color: var(--primary);
    }

    .message-time {
        font-size: 11px;
        color: var(--secondary);
        margin-top: 4px;
        opacity: 0.8;
    }

    /* Input fields */
    .stTextInput > div > div > input {
        background: var(--bg-input);
        border: 1px solid rgba(255, 255, 255, 0.1);
        color: var(--primary);
        border-radius: 12px;
        padding: 14px 16px;
    }

    .stTextInput > div > div > input:focus {
        border-color: var(--accent-pink);
        box-shadow: 0 0 0 2px rgba(255, 42, 109, 0.1);
    }

    /* Status indicators */
    .status-indicator {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        padding: 6px 12px;
        background: rgba(157, 78, 221, 0.1);
        border-radius: 20px;
        font-size: 12px;
        margin-bottom: 16px;
    }

    .status-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        background: var(--accent-cyan);
        animation: blink 2s infinite;
    }

    .status-dot.active {
        background: #4ade80;
    }

    .status-dot.idle {
        background: #fbbf24;
    }

    @keyframes blink {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }

    /* Divider */
    .divider {
        height: 1px;
        background: linear-gradient(90deg, 
            transparent 0%, 
            rgba(255, 42, 109, 0.3) 50%, 
            transparent 100%);
        margin: 24px 0;
    }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, 
            rgba(255, 42, 109, 0.05) 0%, 
            rgba(157, 78, 221, 0.05) 100%);
        border: 1px solid rgba(255, 42, 109, 0.1);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
    }

    .metric-value {
        font-size: 24px;
        font-weight: 700;
        background: var(--gradient-pink-purple);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 8px 0;
    }

    .metric-label {
        font-size: 12px;
        color: var(--secondary);
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    /* Warning/Info boxes */
    .warning-box {
        background: rgba(255, 42, 109, 0.1);
        border: 1px solid rgba(255, 42, 109, 0.3);
        border-radius: 12px;
        padding: 16px;
        margin: 16px 0;
    }

    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }

    ::-webkit-scrollbar-track {
        background: var(--bg-secondary);
    }

    ::-webkit-scrollbar-thumb {
        background: var(--gradient-pink-purple);
        border-radius: 4px;
    }

    ::-webkit-scrollbar-thumb:hover {
        background: var(--accent-pink);
    }
</style>
""", unsafe_allow_html=True)


class VoiceAssistant:
    def __init__(self):
        self.voice_active = False
        self.engine = None
        self.setup_voice_engine()

    def setup_voice_engine(self):
        """Configure voice engine settings if available"""
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                voices = self.engine.getProperty('voices')
                if len(voices) > 1:
                    self.engine.setProperty('voice', voices[1].id)  # Female voice
                self.engine.setProperty('rate', 180)
                self.engine.setProperty('volume', 0.9)
            except Exception as e:
                st.error(f"Failed to initialize text-to-speech: {e}")

    def speak(self, text):
        """Convert text to speech if available"""
        if not TTS_AVAILABLE or self.engine is None:
            return

        def speak_thread():
            try:
                self.engine.say(text)
                self.engine.runAndWait()
                self.voice_active = False
            except Exception as e:
                st.error(f"Speech synthesis failed: {e}")

        self.voice_active = True
        thread = threading.Thread(target=speak_thread)
        thread.start()

    def listen(self):
        """Listen for voice input if available"""
        if not SPEECH_RECOGNITION_AVAILABLE:
            return "Speech recognition is not available. Please install PyAudio."

        try:
            recognizer = sr.Recognizer()
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(source, duration=0.5)
                audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)

                try:
                    text = recognizer.recognize_google(audio)
                    return text
                except sr.UnknownValueError:
                    return "I couldn't understand that. Could you please repeat?"
                except sr.RequestError:
                    return "Speech service is currently unavailable."
                except sr.WaitTimeoutError:
                    return None
        except Exception as e:
            return f"Microphone error: {str(e)}. Please check your microphone connection."

    def process_command(self, command):
        """Process user commands"""
        command = command.lower()

        # Enhanced responses
        responses = {
            'hello': "Hello! I'm Nexus, your AI assistant. How can I help you today?",
            'hi': "Hi there! What can I do for you?",
            'time': f"The current time is {datetime.now().strftime('%I:%M %p')}",
            'date': f"Today is {datetime.now().strftime('%A, %B %d, %Y')}",
            'help': "I can help you with: checking time/date, setting reminders, answering questions, telling jokes, and more! Just ask me anything.",
            'thank you': "You're welcome! Always happy to help. 😊",
            'goodbye': "Goodbye! Feel free to call me anytime you need assistance.",
            'your name': "I'm Nexus, your personal AI voice assistant!",
            'joke': "Why don't scientists trust atoms? Because they make up everything! 😄",
            'weather': "I'd need to connect to a weather service for accurate information. Would you like me to help you find weather updates online?",
            'reminder': "I can help you set reminders. What would you like to be reminded about and when?",
        }

        for key in responses:
            if key in command:
                return responses[key]

        # Default response for unhandled commands
        return f"I heard: '{command}'. I'm constantly learning, but I don't have a specific response for that yet. Try asking about time, date, or telling a joke!"


def main():
    # Initialize session state
    if 'assistant' not in st.session_state:
        st.session_state.assistant = VoiceAssistant()
    if 'conversation' not in st.session_state:
        st.session_state.conversation = []
    if 'is_listening' not in st.session_state:
        st.session_state.is_listening = False
    if 'voice_enabled' not in st.session_state:
        st.session_state.voice_enabled = True

    # Header
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<h1 style='text-align: center; margin-bottom: 0.5rem;'>🤖 Nexus AI</h1>",
                    unsafe_allow_html=True)
        st.markdown(
            "<p style='text-align: center; color: var(--secondary); font-size: 14px;'>Your Intelligent Voice Assistant</p>",
            unsafe_allow_html=True)

    # Show warnings if modules are missing
    if not SPEECH_RECOGNITION_AVAILABLE:
        st.markdown("""
        <div class="warning-box">
            <h4>⚠️ Voice Input Unavailable</h4>
            <p>Speech recognition requires PyAudio. Install it with:</p>
            <code>pip install pipwin<br>pipwin install pyaudio</code>
            <p style='margin-top: 10px;'>You can still use text input for now.</p>
        </div>
        """, unsafe_allow_html=True)

    if not TTS_AVAILABLE:
        st.markdown("""
        <div class="warning-box">
            <h4>⚠️ Voice Output Unavailable</h4>
            <p>Text-to-speech requires pyttsx3. Install it with:</p>
            <code>pip install pyttsx3</code>
            <p style='margin-top: 10px;'>Responses will be text-only for now.</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # Main layout
    main_col1, main_col2 = st.columns([3, 1], gap="large")

    with main_col1:
        # Status card
        col_status1, col_status2, col_status3 = st.columns(3)
        with col_status1:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-value">{}</div>
                <div class="metric-label">Messages</div>
            </div>
            """.format(len([msg for msg in st.session_state.conversation if msg[0] == "user"])),
                        unsafe_allow_html=True)

        with col_status2:
            status = "Active" if hasattr(st.session_state.assistant,
                                         'voice_active') and st.session_state.assistant.voice_active else "Ready"
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{status}</div>
                <div class="metric-label">Status</div>
            </div>
            """, unsafe_allow_html=True)

        with col_status3:
            st.markdown("""
            <div class="metric-card">
                <div class="metric-value">{}</div>
                <div class="metric-label">Responses</div>
            </div>
            """.format(len([msg for msg in st.session_state.conversation if msg[0] == "assistant"])),
                        unsafe_allow_html=True)

        # Chat container
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("<h3>💬 Conversation</h3>", unsafe_allow_html=True)

        chat_container = st.container(height=400)

        with chat_container:
            if not st.session_state.conversation:
                st.markdown("""
                <div style='text-align: center; padding: 40px 20px; color: var(--secondary);'>
                    <h4 style='margin-bottom: 10px;'>Start a Conversation</h4>
                    <p>Type a message below to begin.</p>
                    <p style='font-size: 12px; margin-top: 20px;'>
                        Try saying: "Hello", "What time is it?", or "Tell me a joke"
                    </p>
                </div>
                """, unsafe_allow_html=True)
            else:
                for speaker, message, timestamp in st.session_state.conversation[-20:]:
                    if speaker == "user":
                        st.markdown(f"""
                        <div class="message-container user-message">
                            <div class="message-bubble user-bubble">
                                {message}
                                <div class="message-time">{timestamp}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div class="message-container assistant-message">
                            <div class="message-bubble assistant-bubble">
                                {message}
                                <div class="message-time">{timestamp}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        # Input area
        input_col1, input_col2 = st.columns([4, 1])
        with input_col1:
            user_input = st.text_input(
                "Type your message:",
                placeholder="Ask me anything...",
                label_visibility="collapsed"
            )
        with input_col2:
            if st.button("Send", use_container_width=True) and user_input:
                response = st.session_state.assistant.process_command(user_input)
                timestamp = datetime.now().strftime("%H:%M")

                st.session_state.conversation.append(("user", user_input, timestamp))
                st.session_state.conversation.append(("assistant", response, timestamp))

                if st.session_state.voice_enabled and TTS_AVAILABLE:
                    st.session_state.assistant.speak(response)
                st.rerun()

    with main_col2:
        # Control panel
        st.markdown('<div class="card">', unsafe_allow_html=True)
        st.markdown("<h3>🎛️ Controls</h3>", unsafe_allow_html=True)

        # Voice toggle
        if TTS_AVAILABLE:
            voice_enabled = st.toggle(
                "Voice Output",
                value=st.session_state.voice_enabled,
                key="voice_toggle"
            )
            st.session_state.voice_enabled = voice_enabled
        else:
            st.info("Voice output unavailable")
            st.session_state.voice_enabled = False

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        # Voice control button
        st.markdown("<h4>Voice Input</h4>", unsafe_allow_html=True)

        if SPEECH_RECOGNITION_AVAILABLE:
            # Animated voice button
            button_class = "voice-btn-active" if st.session_state.is_listening else ""
            if st.button(
                    "🎤 Start Listening" if not st.session_state.is_listening else "🔴 Listening...",
                    key="voice_button",
                    type="primary"
            ):
                st.session_state.is_listening = True
                st.rerun()

            if st.session_state.is_listening:
                with st.spinner("Listening... Speak now!"):
                    command = st.session_state.assistant.listen()
                    if command:
                        response = st.session_state.assistant.process_command(command)
                        timestamp = datetime.now().strftime("%H:%M")

                        st.session_state.conversation.append(("user", command, timestamp))
                        st.session_state.conversation.append(("assistant", response, timestamp))

                        if st.session_state.voice_enabled and TTS_AVAILABLE:
                            st.session_state.assistant.speak(response)
                    st.session_state.is_listening = False
                    st.rerun()
        else:
            st.button("🎤 Voice Input Unavailable", disabled=True, use_container_width=True)
            st.info("Install PyAudio to enable voice input")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        # Voice settings (only if TTS is available)
        if TTS_AVAILABLE and st.session_state.assistant.engine is not None:
            st.markdown("<h4>Voice Settings</h4>", unsafe_allow_html=True)

            voice_rate = st.slider(
                "Speech Speed",
                min_value=50,
                max_value=300,
                value=180,
                step=10,
                key="voice_speed"
            )
            st.session_state.assistant.engine.setProperty('rate', voice_rate)

            voice_volume = st.slider(
                "Volume",
                min_value=0.0,
                max_value=1.0,
                value=0.9,
                step=0.1,
                key="voice_volume"
            )
            st.session_state.assistant.engine.setProperty('volume', voice_volume)
        else:
            st.markdown("<h4>Voice Settings</h4>", unsafe_allow_html=True)
            st.info("Install pyttsx3 to adjust voice settings")

        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

        # Quick actions
        st.markdown("<h4>Quick Actions</h4>", unsafe_allow_html=True)

        col_act1, col_act2 = st.columns(2)
        with col_act1:
            if st.button("🕒 Time", use_container_width=True):
                response = st.session_state.assistant.process_command("time")
                timestamp = datetime.now().strftime("%H:%M")
                st.session_state.conversation.append(("user", "What time is it?", timestamp))
                st.session_state.conversation.append(("assistant", response, timestamp))
                if st.session_state.voice_enabled and TTS_AVAILABLE:
                    st.session_state.assistant.speak(response)
                st.rerun()

        with col_act2:
            if st.button("📅 Date", use_container_width=True):
                response = st.session_state.assistant.process_command("date")
                timestamp = datetime.now().strftime("%H:%M")
                st.session_state.conversation.append(("user", "What's the date?", timestamp))
                st.session_state.conversation.append(("assistant", response, timestamp))
                if st.session_state.voice_enabled and TTS_AVAILABLE:
                    st.session_state.assistant.speak(response)
                st.rerun()

        if st.button("🗑️ Clear Chat", use_container_width=True, type="secondary"):
            st.session_state.conversation = []
            st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)

    # Features section
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown("<h3>✨ Features</h3>", unsafe_allow_html=True)

    feat_col1, feat_col2, feat_col3, feat_col4 = st.columns(4)

    with feat_col1:
        st.markdown("""
        <div class="card" style='text-align: center; padding: 20px;'>
            <div style='font-size: 24px; margin-bottom: 10px;'>🎤</div>
            <h4 style='margin-bottom: 8px;'>Voice Control</h4>
            <p style='font-size: 12px; color: var(--secondary);'>Natural speech recognition with high accuracy</p>
        </div>
        """, unsafe_allow_html=True)

    with feat_col2:
        st.markdown("""
        <div class="card" style='text-align: center; padding: 20px;'>
            <div style='font-size: 24px; margin-bottom: 10px;'>🔊</div>
            <h4 style='margin-bottom: 8px;'>Text-to-Speech</h4>
            <p style='font-size: 12px; color: var(--secondary);'>Natural sounding responses with adjustable voice</p>
        </div>
        """, unsafe_allow_html=True)

    with feat_col3:
        st.markdown("""
        <div class="card" style='text-align: center; padding: 20px;'>
            <div style='font-size: 24px; margin-bottom: 10px;'>💾</div>
            <h4 style='margin-bottom: 8px;'>Memory</h4>
            <p style='font-size: 12px; color: var(--secondary);'>Conversation history and context awareness</p>
        </div>
        """, unsafe_allow_html=True)

    with feat_col4:
        st.markdown("""
        <div class="card" style='text-align: center; padding: 20px;'>
            <div style='font-size: 24px; margin-bottom: 10px;'>⚡</div>
            <h4 style='margin-bottom: 8px;'>Fast Response</h4>
            <p style='font-size: 12px; color: var(--secondary);'>Instant processing with minimal latency</p>
        </div>
        """, unsafe_allow_html=True)

    # Installation instructions
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="card">
        <h3>📦 Installation</h3>
        <p style='color: var(--secondary); margin-bottom: 10px;'>If voice features aren't working, install these packages:</p>
        <div style='background: var(--bg-input); padding: 15px; border-radius: 8px; font-family: monospace; font-size: 12px;'>
            <p style='margin: 5px 0;'># Install basic requirements:</p>
            <p style='margin: 5px 0;'>pip install streamlit speechrecognition</p>
            <p style='margin: 5px 0;'><br># For Windows (PyAudio):</p>
            <p style='margin: 5px 0;'>pip install pipwin</p>
            <p style='margin: 5px 0;'>pipwin install pyaudio</p>
            <p style='margin: 5px 0;'><br># For text-to-speech:</p>
            <p style='margin: 5px 0;'>pip install pyttsx3</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Footer
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    footer_col1, footer_col2, footer_col3 = st.columns([1, 2, 1])
    with footer_col2:
        st.markdown("""
        <div style='text-align: center; padding: 20px; color: var(--secondary); font-size: 12px;'>
            <p>Nexus AI Voice Assistant • Version 1.0 • Made with Streamlit</p>
            <p style='margin-top: 8px;'>
                <span style='color: var(--accent-pink);'>●</span>
                <span style='color: var(--accent-purple);'>●</span>
                <span style='color: var(--accent-cyan);'>●</span>
            </p>
        </div>
        """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()