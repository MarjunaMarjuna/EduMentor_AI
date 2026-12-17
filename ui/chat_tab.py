"""
EduMentor AI - Smart Doubt Solver & Concept Learner UI Tab
Cyberpunk Gaming + Hacker-Inspired EdTech Theme
"""
import streamlit as st
from config import SUBJECTS, LEARNING_MODES
from ui.components import format_chat_as_markdown


def render_chat_tab(gemini_service, current_model: str):
    """Renders the interactive AI Doubt Solver & Concept Learner interface."""
    st.markdown("### 💬 Neural Doubt Solver & Concept Decompiler")
    st.caption("Select your target academic domain and neural mode, then input your question, theorem, or numerical problem.")

    # 1. Subject & Mode Controls in Clean Layout
    col_subj, col_mode = st.columns([1.5, 1])

    with col_subj:
        subject_names = list(SUBJECTS.keys())
        current_subj = st.session_state.get("active_subject", subject_names[0])

        # Formatted labels with HUD codes
        format_func = lambda s: f"{SUBJECTS[s]['icon']} {s}  [{SUBJECTS[s].get('hud_code', 'SYS')}]"

        selected_subject = st.selectbox(
            "📚 Select Academic Domain",
            options=subject_names,
            index=subject_names.index(current_subj) if current_subj in subject_names else 0,
            format_func=format_func,
            help="Adapts EduMentor's pedagogical neural pathways to the chosen academic discipline."
        )
        st.session_state["active_subject"] = selected_subject

    with col_mode:
        mode_options = ["Learn", "Solve"]
        current_mode = st.session_state.get("active_mode", "Learn")

        mode_format = lambda m: f"{LEARNING_MODES[m]['icon']} {LEARNING_MODES[m]['hud_title']}"

        selected_mode = st.radio(
            "🎯 Neural Mode",
            options=mode_options,
            index=mode_options.index(current_mode) if current_mode in mode_options else 0,
            format_func=mode_format,
            horizontal=True,
            help="Concept Decompiler (Learn) focuses on foundational clarity. Algorithmic Solver (Solve) provides step-by-step math derivations."
        )
        st.session_state["active_mode"] = selected_mode

    # Display Subject & Mode Banner with Cyberpunk Accents
    subj_info = SUBJECTS[selected_subject]
    mode_info = LEARNING_MODES[selected_mode]

    st.markdown(
        f"""
        <div class="mode-banner">
            <span class="badge-pill badge-subject">{subj_info['icon']} {selected_subject.upper()}</span>
            <span class="badge-pill {mode_info['badge_class']}">{mode_info['icon']} {mode_info['hud_title']}</span>
            <span style="color: var(--text-secondary); font-size: 0.86rem;">{subj_info['description']}</span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 2. Sample Prompt Quick-Pickers
    with st.expander(f"✨ Suggested Queries for {selected_subject} [{subj_info.get('hud_code', '')}]", expanded=False):
        st.caption("Click any query below to execute immediately:")
        prompt_cols = st.columns(2)
        for i, sample in enumerate(subj_info["sample_prompts"]):
            with prompt_cols[i % 2]:
                if st.button(sample, key=f"cyber_prompt_{selected_subject}_{i}", use_container_width=True):
                    st.session_state["pending_prompt"] = sample
                    st.rerun()

    st.divider()

    # 3. Conversation History
    if "chat_messages" not in st.session_state:
        st.session_state["chat_messages"] = [
            {
                "role": "assistant",
                "content": f"⚡ **Neural Link Established.** I am your **{selected_subject}** academic mentor running in **{mode_info['hud_title']}**.\n\n"
                           f"Enter any concept, equation, or coding challenge to initiate deep analysis."
            }
        ]

    # Conversation control buttons
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([1, 1, 2])
    with ctrl_col1:
        if st.button("🗑️ Purge Logs", help="Clear current conversation history"):
            st.session_state["chat_messages"] = [
                {
                    "role": "assistant",
                    "content": f"Logs purged. Ready for next query in **{selected_subject}** ({mode_info['hud_title']})."
                }
            ]
            st.rerun()

    with ctrl_col2:
        chat_markdown = format_chat_as_markdown(
            st.session_state["chat_messages"],
            selected_subject,
            selected_mode
        )
        st.download_button(
            label="📥 Export Neural Logs",
            data=chat_markdown,
            file_name=f"EduMentor_{selected_subject}_{selected_mode}_Logs.md",
            mime="text/markdown",
            help="Download all Q&As from this session as a study markdown file"
        )

    # Render previous messages
    for msg in st.session_state["chat_messages"]:
        avatar = "🧑‍🎓" if msg["role"] == "user" else "⚡"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # 4. Handle Pending Quick-Prompt if clicked
    prompt_to_send = None
    if st.session_state.get("pending_prompt"):
        prompt_to_send = st.session_state.pop("pending_prompt")

    # 5. Chat Input
    user_input = st.chat_input(
        f"Transmit your {selected_subject} doubt ({mode_info['hud_title']})...",
        key="chat_user_input"
    )

    active_prompt = prompt_to_send or user_input

    if active_prompt:
        clean_prompt = active_prompt.strip()
        if not clean_prompt:
            st.warning("Please enter a valid query.")
            return

        # Append User Message
        st.session_state["chat_messages"].append({
            "role": "user",
            "content": clean_prompt
        })

        # Display immediately in UI
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(clean_prompt)

        # Generate Assistant Response
        with st.chat_message("assistant", avatar="⚡"):
            with st.spinner(f"Neural Core formulating step-by-step {selected_mode.lower()} analysis..."):
                response_text = gemini_service.generate_chat_response(
                    messages=st.session_state["chat_messages"],
                    subject=selected_subject,
                    mode=selected_mode,
                    model_name=current_model
                )
                st.markdown(response_text)

        # Append Assistant Response
        st.session_state["chat_messages"].append({
            "role": "assistant",
            "content": response_text
        })
        st.rerun()
