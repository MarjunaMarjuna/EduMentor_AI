"""
EduMentor AI - Premium Cyberpunk Gaming + Hacker-Inspired EdTech Platform
Main Application Entry Point (Streamlit)
"""
import os
import streamlit as st
from config import (
    APP_NAME, APP_TAGLINE, APP_SUB_BANNER, APP_VERSION,
    DEFAULT_MODEL, FREE_TIER_CANDIDATE_MODELS, MODEL_STATUS_FREE_AVAILABLE,
    SUBJECTS, LEARNING_MODES
)
from services.gemini_service import GeminiService
from ui.styles import get_theme_css
from ui.components import render_top_nav, render_hero, render_sidebar
from ui.chat_tab import render_chat_tab
from ui.practice_tab import render_practice_tab
from ui.pdf_tab import render_pdf_tab


# Configure Streamlit page settings
st.set_page_config(
    page_title=f"{APP_NAME} - Next-Gen Academic Neural Interface",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)


def init_session_state():
    """Initializes Streamlit session state keys if not already present."""
    # Dark Mode is the primary visual experience
    if "theme" not in st.session_state:
        st.session_state["theme"] = "dark"

    # API Key preservation hierarchy:
    # 1. Existing st.session_state["gemini_api_key"] (if already entered in browser)
    # 2. os.getenv("GEMINI_API_KEY") (if set in environment or .env)
    # 3. st.secrets.get("GEMINI_API_KEY") (if configured in Streamlit Secrets)
    if "gemini_api_key" not in st.session_state or not st.session_state["gemini_api_key"]:
        env_key = os.getenv("GEMINI_API_KEY", "")
        if not env_key:
            try:
                env_key = st.secrets.get("GEMINI_API_KEY", "")
            except Exception:
                env_key = ""
        st.session_state["gemini_api_key"] = env_key

    if "api_key_status" not in st.session_state:
        if st.session_state.get("gemini_api_key"):
            st.session_state["api_key_status"] = "TOKEN LOADED"
        else:
            st.session_state["api_key_status"] = "UNCONFIGURED"

    if "api_tested_model" not in st.session_state:
        st.session_state["api_tested_model"] = None

    if "active_model" not in st.session_state:
        st.session_state["active_model"] = DEFAULT_MODEL

    if "model_statuses" not in st.session_state:
        st.session_state["model_statuses"] = {
            m: MODEL_STATUS_FREE_AVAILABLE for m in FREE_TIER_CANDIDATE_MODELS
        }

    if "active_subject" not in st.session_state:
        st.session_state["active_subject"] = "Mathematics"

    if "active_mode" not in st.session_state:
        st.session_state["active_mode"] = "Learn"

    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = []

    if "pdf_chat_messages" not in st.session_state:
        st.session_state["pdf_chat_messages"] = []


def render_about_tab():
    """Renders the System Protocol & Guide Tab explaining EduMentor AI features, pedagogy, and design."""
    st.markdown("### ℹ️ System Architecture & Mission Protocol")
    st.markdown(
        f"""
        **{APP_NAME}** is a next-generation, cyberpunk-inspired academic neural companion built to dismantle 
        rote memorization and empower students with deep, first-principles understanding across all STEM and computing disciplines.
        """
    )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### ⚡ Core Operational Systems")
        st.markdown(
            """
            1. **💬 Neural Doubt Solver [SYS.01]:**
               - Deep academic multi-turn reasoning with KaTeX/LaTeX formatting.
               - Conversational context preserved across complex follow-up questions.
               - Deconstructs proofs, formulas, and edge cases.
            
            2. **📚 Multi-Domain Specialization:**
               - **Mathematics (`MATH-SYS`):** Calculus, algebra, linear systems, proofs.
               - **Physics (`PHYS-DYN`):** Coordinate systems, conservation laws, SI units.
               - **Chemistry (`CHEM-RXN`):** Balanced mechanisms, thermodynamics, state symbols.
               - **Biology (`BIO-GEN`):** Structure-function pathways, cascades, etymology.
               - **Computer Science (`CS-CORE`):** Idiomatic code, asymptotic analysis ($O(n)$), debugging.

            3. **🎯 3 Pedagogical Neural Modes:**
               - **Concept Decompiler (Learn):** Intuitive analogies and first principles.
               - **Algorithmic Solver (Solve):** Systematic numerical derivations and sanity checks.
               - **Combat Arena (Practice):** Real-time MCQ drills with distractor trap diagnostics.

            4. **📄 Grounded PDF Data Ingest [SYS.03]:**
               - Pure-Python PyPDF document processing with digital vs scanned detection.
               - Strict document memory grounding with explicit `[Page X]` citations.
            """
        )

    with col2:
        st.markdown("#### 🛠️ Technology Telemetry")
        st.markdown(
            """
            - **Cognitive Engine:** Google Gemini API (`gemini-3.8-flash` / `3.7-flash`)
            - **Official AI SDK:** `google-genai` (2026 Official Standard)
            - **Frontend Framework:** Streamlit (v1.40+)
            - **Document Engine:** PyPDF (Strict client-side parsing)
            - **Mathematical Rendering:** KaTeX & LaTeX
            - **Visual Identity:** Dual Theme (Dark Cyberpunk Hacker & Light Futuristic Neon)
            - **Data Privacy:** In-memory session buffers; zero student telemetry logged on external databases.
            """
        )

        st.markdown("#### 🎮 Quick Deployment Protocol")
        st.markdown(
            """
            1. Input your **Google Gemini API Key** in the sidebar HUD (available free at [Google AI Studio](https://aistudio.google.com/)).
            2. Click **'⚡ Test Link'** to verify real-time connectivity.
            3. Toggle between **🌙 Dark Mode** and **☀️ Light Mode** via the top navigation bar.
            4. Select your **Academic Domain** and **Neural Mode** to start learning!
            """
        )

    st.divider()
    st.caption(f"{APP_NAME} • {APP_VERSION} • Educational Excellence Protocol")


def main():
    """Main application orchestrator."""
    init_session_state()

    # Dynamic Theme CSS Injection based on user's active theme
    current_theme = st.session_state.get("theme", "dark")
    st.markdown(get_theme_css(current_theme), unsafe_allow_html=True)

    # Initialize Gemini Service with active key
    api_key = st.session_state.get("gemini_api_key", "")
    gemini_service = GeminiService(api_key=api_key if api_key else None)

    # 1. Futuristic Top Navigation Bar (with theme toggle & live link status)
    render_top_nav(gemini_service)

    # 2. Cyberpunk Hero Section with 3 Feature Cards
    render_hero()

    # 3. Hacker-Style Sidebar HUD and retrieve runtime settings
    sidebar_config = render_sidebar(gemini_service)
    current_model = st.session_state.get("active_model", sidebar_config["model"])
    gemini_service.active_model = current_model

    # 4. Top-Level Tab Navigation
    tab_chat, tab_practice, tab_pdf, tab_about = st.tabs([
        "💬 Neural Doubt Solver",
        "🎯 Tactical Arena & Quiz",
        "📄 PDF Data Ingest",
        "ℹ️ System Protocol"
    ])

    with tab_chat:
        render_chat_tab(gemini_service, current_model)

    with tab_practice:
        render_practice_tab(gemini_service, current_model)

    with tab_pdf:
        render_pdf_tab(gemini_service, current_model)

    with tab_about:
        render_about_tab()


if __name__ == "__main__":
    main()
