"""
EduMentor AI - PDF Study Assistant UI Tab
Cyberpunk Data Ingestion & Grounded Neural Retrieval
"""
import streamlit as st
from services.pdf_service import PDFService, PDFProcessingError
from config import MAX_PDF_SIZE_MB


def render_pdf_tab(gemini_service, current_model: str):
    """Renders the PDF Document Study Assistant tab with Cyberpunk Data Ingestion UI."""
    st.markdown("### 📄 Data Ingestion & Neural Grounding // PDF Assistant")
    st.caption("Ingest course materials, research manuscripts, or problem sets. Queries are strictly grounded in document memory with verified page citations.")

    # 1. File Uploader
    uploaded_file = st.file_uploader(
        "Ingest Academic PDF Dataset (Max 15MB)",
        type=["pdf"],
        help="Upload lecture notes, textbooks, or syllabus sheets in PDF format."
    )

    if not uploaded_file:
        st.info("📂 **STANDBY:** Awaiting document ingestion. Upload an academic PDF to activate neural grounding.")
        if "cached_pdf_data" in st.session_state:
            del st.session_state["cached_pdf_data"]
            st.session_state["pdf_chat_messages"] = []
        return

    # Check file size limit
    file_bytes = uploaded_file.getvalue()
    file_size_mb = len(file_bytes) / (1024 * 1024)
    if file_size_mb > MAX_PDF_SIZE_MB:
        st.error(f"⚠️ Payload limit exceeded: File size ({file_size_mb:.1f} MB) exceeds maximum capacity of {MAX_PDF_SIZE_MB} MB.")
        return

    # Process and cache PDF text
    current_pdf_name = uploaded_file.name
    cached_data = st.session_state.get("cached_pdf_data")

    if not cached_data or cached_data.get("filename") != current_pdf_name:
        with st.spinner(f"Decompiling text buffer from '{current_pdf_name}' via PyPDF..."):
            try:
                pdf_data = PDFService.extract_pdf_data(file_bytes, current_pdf_name)
                st.session_state["cached_pdf_data"] = pdf_data
                st.session_state["pdf_chat_messages"] = [
                    {
                        "role": "assistant",
                        "content": f"⚡ **Data Ingest Complete.** Ingested **'{current_pdf_name}'** ({pdf_data['total_pages']} pages, ~{pdf_data['total_words']:,} words).\n\n"
                                   f"All queries will be strictly grounded in this document with exact page citations."
                    }
                ]
            except PDFProcessingError as pe:
                st.error(f"Ingestion Error: {str(pe)}")
                return
            except Exception as e:
                st.error(f"Unexpected parsing anomaly: {str(e)}")
                return

    pdf_data = st.session_state["cached_pdf_data"]

    # 2. Document Telemetry Cards
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-value">{pdf_data['total_pages']}</div>
                <div class="stat-label">Total Pages</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col_m2:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-value">{pdf_data['total_words']:,}</div>
                <div class="stat-label">Extracted Words</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col_m3:
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-value">{pdf_data['total_chars']:,}</div>
                <div class="stat-label">Characters</div>
            </div>
            """,
            unsafe_allow_html=True
        )
    with col_m4:
        status_text = "⚠️ SCANNED" if pdf_data["is_scanned_or_empty"] else "✔ DIGITAL"
        color_val = "var(--neon-magenta)" if pdf_data["is_scanned_or_empty"] else "var(--neon-green)"
        st.markdown(
            f"""
            <div class="stat-card">
                <div class="stat-value" style="font-size: 1.25rem; padding-top: 0.3rem; color: {color_val};">{status_text}</div>
                <div class="stat-label">Dataset Format</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    # Scanned PDF Warning
    if pdf_data.get("warning_message"):
        st.warning(pdf_data["warning_message"])

    # Document Snippet Preview
    with st.expander("🔍 Inspect Extracted Dataset Memory Buffer", expanded=False):
        st.caption("Raw decompiled text segments from current document buffer:")
        st.text_area(
            "Extracted Buffer",
            value=pdf_data["full_text"][:2000] + ("..." if len(pdf_data["full_text"]) > 2000 else ""),
            height=200,
            disabled=True
        )

    st.divider()

    # 3. Document Question Interface
    st.markdown(f"#### 💬 Grounded Query Vector: `{pdf_data['filename']}`")

    # Sample Quick Questions
    sample_pdf_queries = [
        "Synthesize key takeaways and core theorems in 5 concise bullet points.",
        "Extract all formulas, definitions, and equations mentioned along with page numbers.",
        "Explain the primary thesis or problem formulation of this document.",
        "What empirical results or conclusions are substantiated in the text?"
    ]

    with st.expander("💡 Tactical Query Suggestions", expanded=False):
        quick_cols = st.columns(2)
        for i, q_text in enumerate(sample_pdf_queries):
            with quick_cols[i % 2]:
                if st.button(q_text, key=f"quick_cyber_pdf_q_{i}", use_container_width=True):
                    st.session_state["pending_pdf_query"] = q_text
                    st.rerun()

    # Clear chat button
    c_btn1, _ = st.columns([1, 3])
    with c_btn1:
        if st.button("🗑️ Reset Ingestion Logs", key="clear_pdf_chat_btn"):
            st.session_state["pdf_chat_messages"] = [
                {
                    "role": "assistant",
                    "content": f"Logs reset for **'{pdf_data['filename']}'**. Transmit your query."
                }
            ]
            st.rerun()

    # Render previous Q&A
    if "pdf_chat_messages" not in st.session_state:
        st.session_state["pdf_chat_messages"] = []

    for msg in st.session_state["pdf_chat_messages"]:
        avatar = "🧑‍🎓" if msg["role"] == "user" else "📄"
        with st.chat_message(msg["role"], avatar=avatar):
            st.markdown(msg["content"])

    # Handle pending query
    query_to_send = None
    if st.session_state.get("pending_pdf_query"):
        query_to_send = st.session_state.pop("pending_pdf_query")

    # PDF Chat Input
    pdf_user_input = st.chat_input(
        f"Transmit query grounded in {pdf_data['filename']}...",
        key="pdf_chat_input"
    )

    active_query = query_to_send or pdf_user_input

    if active_query:
        clean_query = active_query.strip()
        if not clean_query:
            st.warning("Query cannot be empty.")
            return

        if not gemini_service.is_configured():
            st.error("⚠️ Neural Link offline: Please provide your Gemini API key in the sidebar.")
            return

        # Display user message
        st.session_state["pdf_chat_messages"].append({
            "role": "user",
            "content": clean_query
        })
        with st.chat_message("user", avatar="🧑‍🎓"):
            st.markdown(clean_query)

        # Generate Grounded Response
        with st.chat_message("assistant", avatar="📄"):
            with st.spinner(f"Grounding query in '{pdf_data['filename']}' with page citations..."):
                answer = gemini_service.generate_pdf_qa(
                    document_name=pdf_data["filename"],
                    document_context=pdf_data["full_text"],
                    student_question=clean_query,
                    model_name=current_model
                )
                st.markdown(answer)

        st.session_state["pdf_chat_messages"].append({
            "role": "assistant",
            "content": answer
        })
        st.rerun()
