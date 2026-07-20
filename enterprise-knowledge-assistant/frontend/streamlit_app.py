"""
Enterprise Knowledge Assistant - Streamlit Frontend

A modern, theme-able chat interface for the RAG-based knowledge assistant.
Features dark, light, and pastel pink themes with polished UI.

To run:
    cd frontend
    streamlit run streamlit_app.py

Make sure the FastAPI backend is running on http://localhost:8000
"""
import streamlit as st
import requests
from datetime import datetime
from typing import Dict, Any


# =============================================================================
# CONFIGURATION
# =============================================================================

API_BASE_URL = "http://localhost:8000"
QUERY_ENDPOINT = f"{API_BASE_URL}/chat/query"
STATUS_ENDPOINT = f"{API_BASE_URL}/chat/status"

st.set_page_config(
    page_title="AesthetiQ AI",
    page_icon="🎃",
    layout="centered",
    initial_sidebar_state="expanded"
)


# =============================================================================
# THEME DEFINITIONS
# =============================================================================

THEMES = {
    "Dark": {
        "name": "Dark",
        "bg_primary": "#0e1117",
        "bg_secondary": "#1a1d24",
        "bg_tertiary": "#262730",
        "text_primary": "#fafafa",
        "text_secondary": "#b0b0b0",
        "accent": "#00d4aa",
        "accent_hover": "#00f5c4",
        "user_bubble": "#2d5a88",
        "assistant_bubble": "#1e3a5f",
        "border": "#333640",
        "success": "#00d4aa",
        "error": "#ff6b6b",
        "warning": "#ffa500",
        "card_shadow": "rgba(0, 0, 0, 0.3)",
    },
    "Light": {
        "name": "Light",
        "bg_primary": "#ffffff",
        "bg_secondary": "#f8f9fa",
        "bg_tertiary": "#e9ecef",
        "text_primary": "#1a1a2e",
        "text_secondary": "#6c757d",
        "accent": "#0066cc",
        "accent_hover": "#0052a3",
        "user_bubble": "#0066cc",
        "assistant_bubble": "#f1f3f4",
        "border": "#dee2e6",
        "success": "#28a745",
        "error": "#dc3545",
        "warning": "#ffc107",
        "card_shadow": "rgba(0, 0, 0, 0.1)",
    },
    "Pastel Pink": {
        "name": "Pastel Pink",
        "bg_primary": "#fff5f7",
        "bg_secondary": "#ffe4ec",
        "bg_tertiary": "#ffd6e0",
        "text_primary": "#4a3f4c",
        "text_secondary": "#7d6b7d",
        "accent": "#e91e8c",
        "accent_hover": "#c4167a",
        "user_bubble": "#f8a5c2",
        "assistant_bubble": "#fff0f5",
        "border": "#f5c6d6",
        "success": "#a8e6cf",
        "error": "#ff8a9b",
        "warning": "#ffd3b6",
        "card_shadow": "rgba(233, 30, 140, 0.1)",
    }
}


def get_theme_css(theme: Dict[str, str]) -> str:
    """Generate CSS for the selected theme."""
    return f"""
    <style>
    /* =================================================================
       IMPORTS & ROOT
       ================================================================= */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    :root {{
        --bg-primary: {theme['bg_primary']};
        --bg-secondary: {theme['bg_secondary']};
        --bg-tertiary: {theme['bg_tertiary']};
        --text-primary: {theme['text_primary']};
        --text-secondary: {theme['text_secondary']};
        --accent: {theme['accent']};
        --accent-hover: {theme['accent_hover']};
        --border: {theme['border']};
        --card-shadow: {theme['card_shadow']};
    }}

    /* =================================================================
       GLOBAL STYLES
       ================================================================= */
    .stApp {{
        background-color: {theme['bg_primary']} !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }}

    .stApp > header {{
        background-color: transparent !important;
    }}

    .main .block-container {{
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
        max-width: 900px !important;
    }}

    /* =================================================================
       TYPOGRAPHY
       ================================================================= */
    h1, h2, h3, h4, h5, h6, p, span, div, label {{
        color: {theme['text_primary']} !important;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }}

    .stMarkdown p {{
        color: {theme['text_primary']} !important;
        line-height: 1.6 !important;
    }}

    /* =================================================================
       HEADER BANNER
       ================================================================= */
    .header-banner {{
        background: linear-gradient(145deg, {theme['bg_secondary']}, {theme['bg_tertiary']});
        border-radius: 20px;
        padding: 2.5rem 2rem;
        margin-bottom: 2rem;
        border: 1px solid {theme['border']};
        text-align: center;
        position: relative;
        overflow: hidden;
    }}

    .header-banner::before {{
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, {theme['accent']}, {theme['accent_hover']}, {theme['accent']});
    }}

    .hero-title {{
        font-size: 2.6rem !important;
        font-weight: 800 !important;
        letter-spacing: 1.5px !important;
        margin: 0 0 0.75rem 0 !important;
        color: {theme['text_primary']} !important;
        text-rendering: optimizeLegibility !important;
        -webkit-font-smoothing: antialiased !important;
        -moz-osx-font-smoothing: grayscale !important;
    }}

    .hero-title .accent {{
        color: {theme['accent']} !important;
    }}

    .hero-subtitle {{
        color: {theme['text_secondary']} !important;
        font-size: 1.05rem !important;
        font-weight: 400 !important;
        margin: 0 !important;
        letter-spacing: 0.3px !important;
    }}

    /* =================================================================
       SIDEBAR
       ================================================================= */
    [data-testid="stSidebar"] {{
        background-color: {theme['bg_secondary']} !important;
        border-right: 1px solid {theme['border']} !important;
    }}

    [data-testid="stSidebar"] > div:first-child {{
        padding-top: 1.5rem !important;
    }}

    [data-testid="stSidebar"] .stMarkdown {{
        color: {theme['text_primary']} !important;
    }}

    .sidebar-header {{
        background: linear-gradient(135deg, {theme['accent']}15, transparent);
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        border: 1px solid {theme['border']};
    }}

    .sidebar-section {{
        background-color: {theme['bg_tertiary']};
        border-radius: 12px;
        padding: 1rem;
        margin-bottom: 1rem;
        border: 1px solid {theme['border']};
    }}

    /* =================================================================
       CHAT MESSAGES (Streamlit native)
       ================================================================= */
    [data-testid="stChatMessage"] {{
        background-color: {theme['bg_secondary']} !important;
        border: 1px solid {theme['border']} !important;
        border-radius: 16px !important;
        padding: 1rem !important;
        margin-bottom: 0.75rem !important;
    }}

    [data-testid="stChatMessage"] p {{
        color: {theme['text_primary']} !important;
        line-height: 1.6 !important;
    }}

    [data-testid="stChatMessage"] .stCaption {{
        color: {theme['text_secondary']} !important;
        font-size: 0.75rem !important;
        opacity: 0.8 !important;
        margin-top: 0.5rem !important;
    }}

    /* User message styling */
    [data-testid="stChatMessage"][data-testid*="user"] {{
        background: linear-gradient(135deg, {theme['user_bubble']}40, {theme['user_bubble']}20) !important;
    }}

    /* Avatar styling */
    [data-testid="stChatMessage"] [data-testid="stAvatar"] {{
        background: linear-gradient(135deg, {theme['accent']}, {theme['accent_hover']}) !important;
        border-radius: 50% !important;
    }}

    /* =================================================================
       SOURCE CITATION
       ================================================================= */
    .source-citation {{
        margin-top: 0.5rem;
        font-size: 0.75rem;
        color: {theme['text_secondary']};
        opacity: 0.8;
    }}

    /* =================================================================
       INPUT STYLING
       ================================================================= */
    .stTextInput > div > div > input {{
        background-color: {theme['bg_secondary']} !important;
        border: 2px solid {theme['border']} !important;
        border-radius: 12px !important;
        color: {theme['text_primary']} !important;
        padding: 0.75rem 1rem !important;
        font-size: 1rem !important;
        transition: all 0.2s ease !important;
    }}

    .stTextInput > div > div > input:focus {{
        border-color: {theme['accent']} !important;
        box-shadow: 0 0 0 3px {theme['accent']}30 !important;
    }}

    .stTextInput > div > div > input::placeholder {{
        color: {theme['text_secondary']} !important;
    }}

    /* =================================================================
       BUTTONS
       ================================================================= */
    .stButton > button {{
        background: linear-gradient(135deg, {theme['accent']}, {theme['accent_hover']}) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.75rem 1.5rem !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 12px {theme['accent']}40 !important;
    }}

    .stButton > button:hover {{
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px {theme['accent']}50 !important;
    }}

    .stButton > button:active {{
        transform: translateY(0) !important;
    }}

    /* =================================================================
       STATUS INDICATORS
       ================================================================= */
    .status-indicator {{
        display: flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.5rem 0.75rem;
        border-radius: 8px;
        font-size: 0.85rem;
        font-weight: 500;
    }}

    .status-connected {{
        background-color: {theme['success']}20;
        color: {theme['success']} !important;
        border: 1px solid {theme['success']}40;
    }}

    .status-error {{
        background-color: {theme['error']}20;
        color: {theme['error']} !important;
        border: 1px solid {theme['error']}40;
    }}

    .status-pending {{
        background-color: {theme['warning']}20;
        color: {theme['warning']} !important;
        border: 1px solid {theme['warning']}40;
    }}

    .status-dot {{
        width: 8px;
        height: 8px;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }}

    .status-dot.connected {{ background-color: {theme['success']}; }}
    .status-dot.error {{ background-color: {theme['error']}; }}
    .status-dot.pending {{ background-color: {theme['warning']}; }}

    @keyframes pulse {{
        0%, 100% {{ opacity: 1; }}
        50% {{ opacity: 0.5; }}
    }}

    /* =================================================================
       LOADING SPINNER
       ================================================================= */
    .loading-container {{
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        padding: 2rem;
        gap: 1rem;
    }}

    .loading-spinner {{
        width: 50px;
        height: 50px;
        border: 4px solid {theme['border']};
        border-top: 4px solid {theme['accent']};
        border-radius: 50%;
        animation: spin 1s linear infinite;
    }}

    @keyframes spin {{
        0% {{ transform: rotate(0deg); }}
        100% {{ transform: rotate(360deg); }}
    }}

    .loading-text {{
        color: {theme['text_secondary']} !important;
        font-size: 0.9rem;
        animation: fadeInOut 1.5s ease-in-out infinite;
    }}

    @keyframes fadeInOut {{
        0%, 100% {{ opacity: 0.5; }}
        50% {{ opacity: 1; }}
    }}

    /* =================================================================
       WELCOME CARD
       ================================================================= */
    .welcome-card {{
        background: linear-gradient(135deg, {theme['bg_secondary']}, {theme['bg_tertiary']});
        border: 1px solid {theme['border']};
        border-radius: 16px;
        padding: 3rem 2rem;
        text-align: center;
        margin: 2rem 0;
    }}

    .welcome-card h3 {{
        color: {theme['text_primary']} !important;
        font-size: 1.5rem !important;
        margin-bottom: 0.5rem !important;
    }}

    .welcome-card p {{
        color: {theme['text_secondary']} !important;
    }}

    .example-queries {{
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
        justify-content: center;
        margin-top: 1.5rem;
    }}

    .example-query {{
        background-color: {theme['accent']}15;
        border: 1px solid {theme['accent']}30;
        border-radius: 20px;
        padding: 0.5rem 1rem;
        font-size: 0.85rem;
        color: {theme['accent']} !important;
        cursor: pointer;
        transition: all 0.2s ease;
    }}

    .example-query:hover {{
        background-color: {theme['accent']}25;
        transform: translateY(-2px);
    }}

    /* =================================================================
       SLIDER & SELECT
       ================================================================= */
    .stSlider > div > div {{
        background-color: {theme['border']} !important;
    }}

    .stSlider > div > div > div > div {{
        background-color: {theme['accent']} !important;
    }}

    .stSelectbox > div > div {{
        background-color: {theme['bg_secondary']} !important;
        border-color: {theme['border']} !important;
        border-radius: 8px !important;
    }}

    .stSelectbox > div > div > div {{
        color: {theme['text_primary']} !important;
    }}

    /* =================================================================
       EXPANDER
       ================================================================= */
    .streamlit-expanderHeader {{
        background-color: {theme['bg_tertiary']} !important;
        border-radius: 8px !important;
        color: {theme['text_primary']} !important;
    }}

    .streamlit-expanderContent {{
        background-color: {theme['bg_secondary']} !important;
        border: 1px solid {theme['border']} !important;
        border-top: none !important;
    }}

    /* =================================================================
       ALERTS
       ================================================================= */
    .stAlert {{
        border-radius: 12px !important;
        border: none !important;
    }}

    [data-testid="stAlert"] {{
        background-color: {theme['bg_secondary']} !important;
        border: 1px solid {theme['border']} !important;
    }}

    /* =================================================================
       FOOTER
       ================================================================= */
    .footer {{
        text-align: center;
        padding: 1.5rem;
        margin-top: 2rem;
        border-top: 1px solid {theme['border']};
        color: {theme['text_secondary']} !important;
        font-size: 0.8rem;
    }}

    .footer a {{
        color: {theme['accent']} !important;
        text-decoration: none;
    }}

    .footer a:hover {{
        text-decoration: underline;
    }}

    /* =================================================================
       SCROLLBAR
       ================================================================= */
    ::-webkit-scrollbar {{
        width: 8px;
        height: 8px;
    }}

    ::-webkit-scrollbar-track {{
        background: {theme['bg_secondary']};
    }}

    ::-webkit-scrollbar-thumb {{
        background: {theme['border']};
        border-radius: 4px;
    }}

    ::-webkit-scrollbar-thumb:hover {{
        background: {theme['text_secondary']};
    }}

    /* =================================================================
       DIVIDER
       ================================================================= */
    hr {{
        border: none !important;
        border-top: 1px solid {theme['border']} !important;
        margin: 1rem 0 !important;
    }}

    /* =================================================================
       STAT CARDS
       ================================================================= */
    .stat-card {{
        background-color: {theme['bg_tertiary']};
        border: 1px solid {theme['border']};
        border-radius: 8px;
        padding: 0.75rem;
        margin: 0.25rem 0;
    }}

    .stat-label {{
        font-size: 0.7rem;
        color: {theme['text_secondary']} !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }}

    .stat-value {{
        font-size: 1.1rem;
        font-weight: 600;
        color: {theme['accent']} !important;
    }}
    </style>
    """


# =============================================================================
# API FUNCTIONS
# =============================================================================

def check_backend_status() -> Dict[str, Any]:
    """Check if the backend API is running and get its status."""
    try:
        response = requests.get(STATUS_ENDPOINT, timeout=5)
        if response.status_code == 200:
            return {"connected": True, **response.json()}
        else:
            return {"connected": False, "error": f"Status code: {response.status_code}"}
    except requests.exceptions.ConnectionError:
        return {"connected": False, "error": "Cannot connect to backend"}
    except requests.exceptions.Timeout:
        return {"connected": False, "error": "Request timed out"}
    except Exception as e:
        return {"connected": False, "error": str(e)}


def query_knowledge_base(question: str, top_k: int = 3) -> Dict[str, Any]:
    """Send a question to the backend API and get the answer."""
    try:
        response = requests.post(
            QUERY_ENDPOINT,
            json={"question": question, "top_k": top_k},
            headers={"Content-Type": "application/json"},
            timeout=120
        )

        if response.status_code == 200:
            data = response.json()
            return {
                "success": True,
                "answer": data.get("answer", "No answer received"),
                "sources": data.get("sources", [])
            }
        elif response.status_code == 400:
            return {"success": False, "error": "Invalid question. Please try again."}
        elif response.status_code == 503:
            error_detail = response.json().get("detail", "Service unavailable")
            return {"success": False, "error": f"Service unavailable: {error_detail}"}
        else:
            return {"success": False, "error": f"Server error (Status {response.status_code})"}

    except requests.exceptions.ConnectionError:
        return {"success": False, "error": "Cannot connect to backend. Is the server running?"}
    except requests.exceptions.Timeout:
        return {"success": False, "error": "Request timed out. The server might be overloaded."}
    except Exception as e:
        return {"success": False, "error": f"Unexpected error: {str(e)}"}


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def format_timestamp(dt: datetime) -> str:
    """Format a datetime object for display."""
    return dt.strftime("%I:%M %p")


def render_chat_message(role: str, content: str, sources: list = None, timestamp: str = None):
    """Render a styled chat message."""
    is_user = role == "user"

    if is_user:
        # User message
        with st.chat_message("user", avatar="👤"):
            st.write(content)
            if timestamp:
                st.caption(timestamp)
    else:
        # Assistant message
        with st.chat_message("assistant", avatar="🤖"):
            st.write(content)
            if sources:
                sources_text = " • ".join([f"📄 {s}" for s in sources])
                st.caption(sources_text)
            if timestamp:
                st.caption(timestamp)


def render_loading_spinner():
    """Render an animated loading spinner."""
    st.markdown('''
    <div class="loading-container">
        <div class="loading-spinner"></div>
        <div class="loading-text">Searching knowledge base...</div>
    </div>
    ''', unsafe_allow_html=True)


def render_welcome_card():
    """Render the welcome card for empty state."""
    st.markdown('''
    <div class="welcome-card">
        <h3>👋 Welcome!</h3>
        <p>Ask a question about your organization's documents.</p>
        <div class="example-queries">
            <span class="example-query">What is the attendance policy?</span>
            <span class="example-query">How do I request leave?</span>
            <span class="example-query">What are the course objectives?</span>
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_status_indicator(connected: bool, message: str):
    """Render a status indicator."""
    if connected:
        st.markdown(f'''
        <div class="status-indicator status-connected">
            <span class="status-dot connected"></span>
            {message}
        </div>
        ''', unsafe_allow_html=True)
    else:
        st.markdown(f'''
        <div class="status-indicator status-error">
            <span class="status-dot error"></span>
            {message}
        </div>
        ''', unsafe_allow_html=True)


# =============================================================================
# SESSION STATE INITIALIZATION
# =============================================================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "backend_status" not in st.session_state:
    st.session_state.backend_status = None

if "selected_theme" not in st.session_state:
    st.session_state.selected_theme = "Dark"

if "is_loading" not in st.session_state:
    st.session_state.is_loading = False


# =============================================================================
# APPLY THEME
# =============================================================================

current_theme = THEMES[st.session_state.selected_theme]
st.markdown(get_theme_css(current_theme), unsafe_allow_html=True)


# =============================================================================
# SIDEBAR
# =============================================================================

with st.sidebar:
    # Theme selector at top
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("#### 🎨 Theme")
    selected_theme = st.selectbox(
        "Select theme",
        options=list(THEMES.keys()),
        index=list(THEMES.keys()).index(st.session_state.selected_theme),
        label_visibility="collapsed"
    )
    if selected_theme != st.session_state.selected_theme:
        st.session_state.selected_theme = selected_theme
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

    # About section
    st.markdown('<div class="sidebar-header">', unsafe_allow_html=True)
    st.markdown("### ✨ AesthetiQ AI")
    st.markdown("AI-powered answers from your documents")
    st.markdown('</div>', unsafe_allow_html=True)

    # How it works
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("#### How it works")
    st.markdown("""
    1. 📝 Enter your question
    2. 🔍 AI searches documents
    3. 💡 Get grounded answers
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    # Backend status
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("#### 🔌 Connection Status")

    if st.button("Check Connection", use_container_width=True):
        st.session_state.backend_status = check_backend_status()

    status = st.session_state.backend_status
    if status:
        if status.get("connected"):
            render_status_indicator(True, "Connected")
            st.markdown(f'''
            <div class="stat-card">
                <div class="stat-label">Documents Indexed</div>
                <div class="stat-value">{status.get('documents_indexed', 'N/A')}</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">LLM Model</div>
                <div class="stat-value">{status.get('llm_model', 'N/A')}</div>
            </div>
            ''', unsafe_allow_html=True)
        else:
            render_status_indicator(False, status.get('error', 'Not connected'))
    else:
        st.markdown('''
        <div class="status-indicator status-pending">
            <span class="status-dot pending"></span>
            Click to check
        </div>
        ''', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # Settings
    st.markdown('<div class="sidebar-section">', unsafe_allow_html=True)
    st.markdown("#### ⚙️ Settings")
    top_k = st.slider(
        "Sources to retrieve",
        min_value=1,
        max_value=10,
        value=3,
        help="More sources = more context"
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # Clear chat
    st.markdown("---")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()


# =============================================================================
# MAIN CONTENT
# =============================================================================

# Header banner
st.markdown('''
<div class="header-banner">
    <h1 class="hero-title">
        🎃 <span class="accent">Aestheti</span>Q AI
    </h1>
    <p class="hero-subtitle">Your intelligent document assistant</p>
</div>
''', unsafe_allow_html=True)


# Chat history display
if st.session_state.chat_history:
    for chat in st.session_state.chat_history:
        render_chat_message(
            "user",
            chat["question"],
            timestamp=chat.get("timestamp")
        )
        render_chat_message(
            "assistant",
            chat["answer"],
            sources=chat.get("sources"),
            timestamp=chat.get("timestamp")
        )


# Loading state
if st.session_state.is_loading:
    render_loading_spinner()


# Question input form
with st.form(key="question_form", clear_on_submit=True):
    question = st.text_input(
        "Your question:",
        placeholder="Ask anything about your documents...",
        label_visibility="collapsed"
    )
    submit_button = st.form_submit_button(
        label="✨ Ask Question",
        use_container_width=True
    )


# Process question
if submit_button and question:
    if not question.strip():
        st.warning("⚠️ Please enter a question.")
    else:
        # Show loading state
        with st.spinner(""):
            render_loading_spinner()
            result = query_knowledge_base(question.strip(), top_k=top_k)

        if result["success"]:
            # Add to chat history with timestamp
            st.session_state.chat_history.append({
                "question": question,
                "answer": result["answer"],
                "sources": result["sources"],
                "timestamp": format_timestamp(datetime.now())
            })
            st.rerun()
        else:
            st.error(f"❌ {result['error']}")

            if "Cannot connect" in result["error"]:
                st.info("""
                **Start the backend server:**
                ```bash
                cd backend && uvicorn app.main:app --reload
                ```
                """)


# Welcome card for empty state
if not st.session_state.chat_history and not st.session_state.is_loading:
    render_welcome_card()


# Footer
st.markdown(f'''
<div class="footer">
    Powered by <strong>RAG</strong> (Retrieval-Augmented Generation) •
    Ollama • ChromaDB • FastAPI<br>
    <span style="opacity: 0.7;">Theme: {st.session_state.selected_theme}</span>
</div>
''', unsafe_allow_html=True)
