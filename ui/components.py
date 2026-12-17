"""
EduMentor AI - Reusable UI Components & Cyberpunk HUD Navigation
"""
import streamlit as st
from datetime import datetime
from typing import Dict, Any, List
from config import (
    APP_NAME, APP_TAGLINE, APP_SUB_BANNER, APP_VERSION,
    AVAILABLE_MODELS, DEFAULT_MODEL, FREE_TIER_CANDIDATE_MODELS,
    MODEL_STATUS_FREE_AVAILABLE, MODEL_STATUS_TESTING,
    MODEL_STATUS_WORKING, MODEL_STATUS_TEMP_UNAVAILABLE,
    MODEL_STATUS_PAID_INELIGIBLE, SUBJECTS, LEARNING_MODES
)


def render_top_nav(gemini_service):
    """
    Renders the futuristic top navigation bar with brand identity,
    live neural connection indicator, and working theme switcher.
    Accurately distinguishes between:
      - API CONNECTED
      - TOKEN LOADED
      - API ERROR
      - STANDBY
    """
    current_theme = st.session_state.get("theme", "dark")
    api_status = st.session_state.get("api_key_status", "UNCONFIGURED")
    tested_model = st.session_state.get("api_tested_model", DEFAULT_MODEL)

    col_brand, col_status, col_theme = st.columns([2.2, 1.4, 0.9])

    with col_brand:
        st.markdown(
            f"""
            <div class="cyber-brand">
                <span class="cyber-logo-icon">⚡</span>
                <div>
                    <div class="cyber-logo-text">{APP_NAME} <span style="font-size: 0.72rem; color: var(--neon-cyan); border: 1px solid var(--border-color); padding: 1px 6px; border-radius: 4px;">{APP_VERSION}</span></div>
                    <div class="cyber-tagline">{APP_TAGLINE}</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

    with col_status:
        if api_status == "API CONNECTED":
            st.markdown(
                f"""
                <div style="padding-top: 8px;">
                    <div class="hud-status-pill">
                        <span class="hud-pulse-dot"></span>
                        <span style="color: var(--neon-green);">NEURAL LINK: API CONNECTED ({tested_model} • FREE TIER)</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        elif api_status == "TOKEN LOADED":
            st.markdown(
                """
                <div style="padding-top: 8px;">
                    <div class="hud-status-pill">
                        <span class="hud-pulse-dot" style="background-color: #F59E0B; box-shadow: 0 0 8px #F59E0B;"></span>
                        <span style="color: #F59E0B;">TOKEN LOADED (TEST REQUIRED)</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        elif api_status == "API ERROR":
            st.markdown(
                """
                <div style="padding-top: 8px;">
                    <div class="hud-status-pill">
                        <span class="hud-pulse-dot-warn"></span>
                        <span style="color: var(--neon-magenta);">NEURAL LINK: API ERROR</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
        else:
            st.markdown(
                """
                <div style="padding-top: 8px;">
                    <div class="hud-status-pill">
                        <span class="hud-pulse-dot-warn" style="background-color: #64748B; box-shadow: none;"></span>
                        <span style="color: var(--text-secondary);">NEURAL LINK: STANDBY</span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

    with col_theme:
        theme_label = "☀️ Light Mode" if current_theme == "dark" else "🌙 Dark Mode"
        if st.button(theme_label, key="theme_toggle_btn", use_container_width=True):
            st.session_state["theme"] = "light" if current_theme == "dark" else "dark"
            st.rerun()


def render_hero():
    """Renders the Cyberpunk Hero and feature showcase cards."""
    st.markdown(
        f"""
        <div class="cyber-hero">
            <div class="hero-title">{APP_NAME}</div>
            <div class="hero-sub">{APP_SUB_BANNER}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        """
        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-card-header">
                    <span class="feature-icon">💬</span>
                    <span class="feature-hud-tag">SYS.01 // SOLVER</span>
                </div>
                <div class="feature-title">AI Smart Doubt Solver</div>
                <div class="feature-desc">Interactive academic mentor with LaTeX equations, step-by-step logic, and subject specialization.</div>
            </div>
            <div class="feature-card">
                <div class="feature-card-header">
                    <span class="feature-icon">🎯</span>
                    <span class="feature-hud-tag">SYS.02 // ARENA</span>
                </div>
                <div class="feature-title">Tactical Practice & Quiz</div>
                <div class="feature-desc">Adaptive MCQ generation, instant automated grading, diagnostic score cards, and distractor analysis.</div>
            </div>
            <div class="feature-card">
                <div class="feature-card-header">
                    <span class="feature-icon">📄</span>
                    <span class="feature-hud-tag">SYS.03 // INGEST</span>
                </div>
                <div class="feature-title">PDF Study Assistant</div>
                <div class="feature-desc">PyPDF document extraction, scanned doc detection, and strictly grounded answers with page citations.</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_sidebar(gemini_service) -> Dict[str, Any]:
    """
    Renders the hacker-style sidebar with HUD telemetry, secure API configuration,
    dynamic model discovery, and live diagnostics.
    Never exposes or overwrites stored API keys.
    """
    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-header-box">
                <div style="font-family: 'Chakra Petch', sans-serif; font-size: 1.15rem; font-weight: 700; color: var(--neon-cyan);">
                    ⚡ CYBER // HUD
                </div>
                <div style="font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: var(--text-secondary);">
                    SYSTEM TELEMETRY & CONFIG
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("#### 🔐 Neural Link (Gemini API)")

        # Retrieve and preserve currently configured key
        saved_key = st.session_state.get("gemini_api_key", "")
        api_key_input = st.text_input(
            "API Authentication Token",
            value=saved_key,
            type="password",
            help="Your Google Gemini API key from Google AI Studio (aistudio.google.com). Kept strictly in memory.",
            placeholder="AIzaSy..."
        )

        # Update if user entered or changed key
        if api_key_input != saved_key:
            st.session_state["gemini_api_key"] = api_key_input
            gemini_service._init_client(api_key_input)
            if api_key_input.strip():
                st.session_state["api_key_status"] = "TOKEN LOADED"
                # Refresh dynamic free-tier models when key changes
                st.session_state["dynamic_models"] = gemini_service.get_free_tier_models()
            else:
                st.session_state["api_key_status"] = "UNCONFIGURED"
                st.session_state["api_tested_model"] = None

        # Model Status Registry in Session State
        if "model_statuses" not in st.session_state:
            st.session_state["model_statuses"] = {
                m: MODEL_STATUS_FREE_AVAILABLE for m in FREE_TIER_CANDIDATE_MODELS
            }
        for m, s in gemini_service.model_status_cache.items():
            st.session_state["model_statuses"][m] = s

        # Retrieve strictly FREE-TIER eligible models dynamically
        if gemini_service.is_configured():
            if "dynamic_models" not in st.session_state or not st.session_state["dynamic_models"]:
                st.session_state["dynamic_models"] = gemini_service.get_free_tier_models()
            available_model_options = st.session_state["dynamic_models"]
        else:
            available_model_options = list(AVAILABLE_MODELS)

        if not available_model_options:
            available_model_options = list(AVAILABLE_MODELS)

        # Free-Tier Model Selector
        st.markdown("#### 🧠 Free-Tier Neural Core")
        st.caption("Exclusively models with verified Google AI Studio Free Tier access.")

        active_model_in_state = st.session_state.get("active_model", DEFAULT_MODEL)
        if active_model_in_state not in available_model_options and available_model_options:
            active_model_in_state = available_model_options[0]

        default_idx = (
            available_model_options.index(active_model_in_state)
            if active_model_in_state in available_model_options
            else 0
        )

        def _format_model_badge(m: str) -> str:
            st_val = st.session_state["model_statuses"].get(m, MODEL_STATUS_FREE_AVAILABLE)
            badge = gemini_service.get_model_status_badge(st_val)
            return f"{m}  [{badge}]"

        selected_model = st.selectbox(
            "Select Gemini Model",
            options=available_model_options,
            index=default_idx,
            format_func=_format_model_badge,
            help="Free-tier models from Google AI Studio. Pro, enterprise, and paid models are excluded."
        )

        st.session_state["active_model"] = selected_model
        gemini_service.active_model = selected_model

        current_model_status = st.session_state["model_statuses"].get(selected_model, MODEL_STATUS_FREE_AVAILABLE)
        st.caption(f"Status: **{gemini_service.get_model_status_badge(current_model_status)}**")

        # Status & Action Buttons
        current_status = st.session_state.get("api_key_status", "UNCONFIGURED")

        col_b1, col_b2 = st.columns([1, 1])
        with col_b1:
            test_clicked = st.button("⚡ Test Link", use_container_width=True, help="Test selected model with a real generation request")
        with col_b2:
            scan_clicked = st.button("🔍 Auto-Select", use_container_width=True, help="Auto-scan free-tier models and select the best working one")

        if test_clicked:
            if not api_key_input or not api_key_input.strip():
                st.warning("Please enter your Gemini API key first.")
            else:
                st.session_state["model_statuses"][selected_model] = MODEL_STATUS_TESTING
                with st.spinner(f"Testing live generation with {selected_model}..."):
                    status, msg, text = gemini_service.test_single_model(model_name=selected_model)
                    st.session_state["model_statuses"][selected_model] = status

                    if status == MODEL_STATUS_WORKING:
                        st.session_state["api_key_status"] = "API CONNECTED"
                        st.session_state["api_tested_model"] = selected_model
                        st.session_state["active_model"] = selected_model
                        st.toast(f"⚡ Live link verified with {selected_model}!", icon="🚀")
                        st.success(msg)
                    elif status == MODEL_STATUS_TEMP_UNAVAILABLE:
                        st.warning(f"⚠️ `{selected_model}` is temporarily experiencing high demand (503/429). Probing other free-tier models...")
                        best, statuses, summary = gemini_service.auto_scan_and_select_best_free_tier_model(available_model_options)
                        st.session_state["model_statuses"].update(statuses)
                        if best:
                            st.session_state["active_model"] = best
                            st.session_state["api_tested_model"] = best
                            st.session_state["api_key_status"] = "API CONNECTED"
                            st.toast(f"⚡ Switched to working Free-Tier model: {best}!", icon="🎯")
                            st.success(f"✅ Switched to verified free-tier model `{best}`:\n\n{summary}")
                            st.rerun()
                        else:
                            st.session_state["api_key_status"] = "API ERROR"
                            st.error(summary)
                    else:
                        st.session_state["api_key_status"] = "API ERROR"
                        st.error(msg)

        if scan_clicked:
            if not api_key_input or not api_key_input.strip():
                st.warning("Please enter your Gemini API key first.")
            else:
                with st.spinner("Probing Google AI Studio Free Tier models..."):
                    best, statuses, summary = gemini_service.auto_scan_and_select_best_free_tier_model(available_model_options)
                    st.session_state["model_statuses"].update(statuses)
                    if best:
                        st.session_state["active_model"] = best
                        st.session_state["api_tested_model"] = best
                        st.session_state["api_key_status"] = "API CONNECTED"
                        st.toast(f"🎯 Best Free-Tier Model Activated: {best}!", icon="🚀")
                        st.success(summary)
                        st.rerun()
                    else:
                        st.session_state["api_key_status"] = "API ERROR"
                        st.error(summary)

        # Helpful hint if token is loaded but unverified
        if current_status == "TOKEN LOADED":
            st.caption("ℹ️ Token loaded in memory. Click **'⚡ Test Link'** above to verify connectivity.")

        st.divider()

        # Telemetry & Diagnostics
        st.markdown("#### 📊 Live Diagnostics")
        active_subj = st.session_state.get("active_subject", "Mathematics")
        active_mode = st.session_state.get("active_mode", "Learn")
        q_count = len([m for m in st.session_state.get("chat_messages", []) if m["role"] == "user"])
        link_label = current_status if current_status != "UNCONFIGURED" else "OFFLINE"
        link_color = "var(--neon-green)" if current_status == "API CONNECTED" else ("#F59E0B" if current_status == "TOKEN LOADED" else "var(--neon-magenta)")

        st.markdown(
            f"""
            <div style="background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 8px; padding: 0.75rem; font-family: 'JetBrains Mono', monospace; font-size: 0.76rem; color: var(--text-secondary); line-height: 1.6;">
                <div>• SUBJECT: <span style="color: var(--neon-cyan); font-weight: 600;">{active_subj.upper()}</span></div>
                <div>• MODE: <span style="color: var(--neon-blue); font-weight: 600;">{active_mode.upper()}</span></div>
                <div>• QUESTIONS SOLVED: <span style="color: var(--neon-green); font-weight: 600;">{q_count}</span></div>
                <div>• LINK STATUS: <span style="color: {link_color}; font-weight: 600;">{link_label}</span></div>
                <div>• ACTIVE MODEL: <span style="color: var(--neon-cyan); font-weight: 600;">{selected_model}</span></div>
                <div>• TIER: <span style="color: var(--neon-green); font-weight: 600;">FREE TIER (GOOGLE AI STUDIO)</span></div>
                <div>• MODEL STATUS: <span style="color: var(--neon-cyan); font-weight: 600;">{gemini_service.get_model_status_badge(current_model_status)}</span></div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.divider()

        # Student Shortcuts
        with st.expander("🎮 Tactical Command Tips", expanded=False):
            st.markdown(
                """
                - **Concept Decompiler (Learn):** Unpack complex definitions with analogies.
                - **Algorithmic Solver (Solve):** Step-by-step calculus, numericals, and code.
                - **Combat Arena (Practice):** Real-time MCQs with distractor explanations.
                - **Data Ingest (PDF):** Ingest lecture notes with page citations.
                """
            )

        st.caption(f"{APP_NAME} • {APP_VERSION}")

    return {
        "model": selected_model,
        "api_key": api_key_input
    }


def format_chat_as_markdown(messages: List[Dict[str, str]], subject: str, mode: str) -> str:
    """Formats the active conversation history into a cyberpunk study markdown document."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    md_lines = [
        f"# {APP_NAME} // ACADEMIC NEURAL LOGS",
        f"**Subject:** {subject}  ",
        f"**Mode:** {mode}  ",
        f"**Timestamp:** {now}  ",
        "\n---\n"
    ]

    for msg in messages:
        role_label = "🧑‍🎓 Student" if msg["role"] == "user" else "⚡ EduMentor AI"
        md_lines.append(f"### {role_label}\n")
        md_lines.append(msg["content"].strip())
        md_lines.append("\n\n---\n")

    return "\n".join(md_lines)
