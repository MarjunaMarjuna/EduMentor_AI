"""
EduMentor AI - Practice Mode UI Tab
Cyberpunk Tactical Arena with Interactive MCQs, Instant HUD Grading, and Misconception Diagnostics
"""
import streamlit as st
from config import SUBJECTS


# Predefined high-yield topics
SAMPLE_TOPICS = {
    "Mathematics": ["Quadratic Equations", "Differentiation & Chain Rule", "Integration Techniques", "Matrix Operations", "Probability & Bayes Theorem"],
    "Physics": ["Newton's Laws of Motion", "Work, Energy & Power", "Thermodynamics & Heat Engines", "Electromagnetism & Faraday's Law", "Optics & Wave Motion"],
    "Chemistry": ["Chemical Bonding & Hybridization", "Acids, Bases & pH Calculations", "Organic Reaction Mechanisms (SN1/SN2)", "Electrochemistry & Nernst Equation", "Periodic Trends"],
    "Biology": ["Cell Structure & Organelles", "Photosynthesis & Cellular Respiration", "Mendelian Genetics & Inheritance", "Human Circulatory & Excretory System", "DNA Structure & Protein Synthesis"],
    "Computer Science": ["Array & String Algorithms", "Binary Search & Divide and Conquer", "Object-Oriented Programming (OOP)", "Recursion & Dynamic Programming Basics", "Time & Space Complexity (Big-O)"]
}


def render_practice_tab(gemini_service, current_model: str):
    """Renders the Tactical Arena MCQ generation, interaction, and diagnostic scoreboard."""
    st.markdown("### 🎯 Tactical Arena // Knowledge Verification")
    st.caption("Generate subject-calibrated multiple-choice drills to evaluate mastery, identify traps, and reinforce first principles.")

    # 1. Arena Setup Form
    with st.container():
        col_subj, col_diff, col_count = st.columns([1.5, 1, 1])

        with col_subj:
            quiz_subject = st.selectbox(
                "📚 Combat Domain",
                options=list(SUBJECTS.keys()),
                key="quiz_subject_select"
            )

        with col_diff:
            difficulty = st.selectbox(
                "📈 Difficulty Threat Level",
                options=["Easy", "Medium", "Hard"],
                index=1,
                key="quiz_difficulty_select"
            )

        with col_count:
            question_count = st.selectbox(
                "🔢 Drill Size (Questions)",
                options=[3, 4, 5],
                index=0,
                key="quiz_count_select"
            )

        # Topic selection / custom input
        suggested = SAMPLE_TOPICS.get(quiz_subject, [])
        custom_topic = st.text_input(
            "📝 Target Concept / Chapter (or select below)",
            placeholder=f"e.g., {suggested[0] if suggested else 'General'}",
            key="quiz_custom_topic"
        )

        # Quick topic pills
        st.caption("⚡ Popular Combat Modules:")
        topic_cols = st.columns(len(suggested))
        for idx, top in enumerate(suggested):
            with topic_cols[idx]:
                if st.button(top, key=f"cyber_top_{idx}", use_container_width=True):
                    st.session_state["quiz_custom_topic"] = top
                    st.rerun()

        active_topic = (st.session_state.get("quiz_custom_topic") or "").strip()
        if not active_topic:
            active_topic = suggested[0] if suggested else "Fundamentals"

        # Generate Button
        if st.button("🚀 Synthesize Combat Drill", type="primary", use_container_width=True):
            if not gemini_service.is_configured():
                st.error("⚠️ Neural Link offline: Please provide your Gemini API key in the sidebar.")
                return

            with st.spinner(f"Generating {difficulty} tactical drill on '{active_topic}' in {quiz_subject}..."):
                try:
                    quiz_data = gemini_service.generate_quiz(
                        subject=quiz_subject,
                        topic=active_topic,
                        difficulty=difficulty,
                        count=question_count,
                        model_name=current_model
                    )
                    st.session_state["active_quiz"] = quiz_data
                    st.session_state["quiz_submitted"] = False
                    st.session_state["quiz_user_answers"] = {}
                    st.toast("⚡ Combat Drill synthesized! Initiate response.", icon="🎯")
                    st.rerun()
                except Exception as e:
                    st.error(f"Synthesis failed: {str(e)}")

    st.divider()

    # 2. Display Active Quiz
    active_quiz = st.session_state.get("active_quiz")
    if not active_quiz or "questions" not in active_quiz:
        st.info("👆 Configure domain parameters and engage **'Synthesize Combat Drill'** above.")
        return

    questions = active_quiz["questions"]
    is_submitted = st.session_state.get("quiz_submitted", False)

    st.markdown(
        f"""
        <div class="mode-banner">
            <span class="badge-pill badge-practice">ARENA // {active_quiz.get('subject', 'DRILL').upper()}</span>
            <span class="badge-pill badge-subject">{active_quiz.get('topic', 'General')}</span>
            <span class="badge-pill badge-subject">THREAT: {active_quiz.get('difficulty', 'Medium').upper()}</span>
            <span>QUESTIONS: <b>{len(questions)}</b></span>
        </div>
        """,
        unsafe_allow_html=True
    )

    # 3. Render Questions
    user_answers = st.session_state.setdefault("quiz_user_answers", {})

    for idx, q in enumerate(questions):
        q_id = str(q.get("id", idx + 1))
        q_text = q.get("question", "")
        options = q.get("options", {})
        correct_answer = q.get("correct_answer", "").strip().upper()
        explanation = q.get("explanation", "")

        st.markdown(f"#### [NODE {idx + 1}]")
        st.markdown(q_text)

        # Build options list formatted as "A: Option text"
        option_keys = ["A", "B", "C", "D"]
        formatted_options = [f"{opt_key}: {options.get(opt_key, '')}" for opt_key in option_keys if opt_key in options]

        # Determine current selection index
        current_selection = user_answers.get(q_id, None)
        selected_idx = None
        if current_selection:
            for opt_idx, opt_str in enumerate(formatted_options):
                if opt_str.startswith(f"{current_selection}:"):
                    selected_idx = opt_idx
                    break

        selected_option = st.radio(
            f"Select vector for Node {idx + 1}:",
            options=formatted_options,
            index=selected_idx,
            key=f"radio_q_{q_id}",
            disabled=is_submitted,
            label_visibility="collapsed"
        )

        if selected_option and not is_submitted:
            chosen_key = selected_option.split(":")[0].strip()
            user_answers[q_id] = chosen_key

        # If submitted, show grading and explanations
        if is_submitted:
            user_choice = user_answers.get(q_id, "None")
            is_correct = (user_choice == correct_answer)

            if is_correct:
                st.markdown(
                    f"""
                    <div class="quiz-correct-box">
                        <b>[✔ VERIFIED OPTIMAL]</b> Choice <b>{user_choice}</b> is mathematically & conceptually correct.
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f"""
                    <div class="quiz-incorrect-box">
                        <b>[✖ MISCONCEPTION IDENTIFIED]</b> Transmitted: <b>{user_choice}</b> | Optimal Target: <b>{correct_answer}</b>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            with st.expander(f"💡 Neural Diagnostic for Node {idx + 1}", expanded=True):
                st.markdown(explanation)

        st.write("")

    # 4. Action Buttons
    col_sub_btn, col_reset_btn = st.columns([1, 1])

    with col_sub_btn:
        if not is_submitted:
            if st.button("📊 Evaluate Tactical Vector", type="primary", use_container_width=True):
                if len(user_answers) < len(questions):
                    st.warning(f"Incomplete submission: Answered {len(user_answers)} of {len(questions)} nodes.")
                else:
                    st.session_state["quiz_submitted"] = True
                    st.rerun()
        else:
            if st.button("🔄 Re-engage Drill", use_container_width=True):
                st.session_state["quiz_submitted"] = False
                st.session_state["quiz_user_answers"] = {}
                st.rerun()

    with col_reset_btn:
        if st.button("✨ Synthesize New Arena", use_container_width=True):
            st.session_state["active_quiz"] = None
            st.session_state["quiz_submitted"] = False
            st.session_state["quiz_user_answers"] = {}
            st.rerun()

    # 5. Telemetry Scoreboard
    if is_submitted:
        st.divider()
        correct_count = 0
        for idx, q in enumerate(questions):
            q_id = str(q.get("id", idx + 1))
            correct_ans = q.get("correct_answer", "").strip().upper()
            if user_answers.get(q_id) == correct_ans:
                correct_count += 1

        total_q = len(questions)
        pct = int((correct_count / total_q) * 100) if total_q > 0 else 0

        col_s1, col_s2, col_s3 = st.columns(3)
        with col_s1:
            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-value">{correct_count} / {total_q}</div>
                    <div class="stat-label">Verified Correct</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        with col_s2:
            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-value">{pct}%</div>
                    <div class="stat-label">Neural Accuracy</div>
                </div>
                """,
                unsafe_allow_html=True
            )
        with col_s3:
            badge_text = "ELITE MASTERY" if pct >= 80 else ("COMBAT READY" if pct >= 50 else "RECALIBRATION NEEDED")
            st.markdown(
                f"""
                <div class="stat-card">
                    <div class="stat-value" style="font-size: 1.4rem; padding-top: 0.35rem;">{badge_text}</div>
                    <div class="stat-label">Readiness Rating</div>
                </div>
                """,
                unsafe_allow_html=True
            )

        if pct == 100:
            st.success("🌟 **FLAWLESS VECTOR:** 100% precision. Academic concepts completely operational.")
        elif pct >= 66:
            st.info("⚡ **HIGH READINESS:** Strong grasp of foundational logic. Review diagnostic node breakdowns for edge cases.")
        else:
            st.warning("⚠️ **RECALIBRATION RECOMMENDED:** Switch to **Concept Decompiler (Learn)** mode to patch identified misconceptions.")
