# 🎓 EduMentor AI – Intelligent Online Doubt-Solving Chatbot for Students

> **An AI-powered academic learning companion engineered to help students move beyond rote memorization and achieve deep conceptual mastery through interactive doubt-solving, step-by-step problem derivations, practice quizzes, and grounded document analysis.**

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-FF4B4B.svg)](https://streamlit.io/)
[![Google Gemini API](https://img.shields.io/badge/Google%20Gen%20AI-SDK%20v1.0+-4285F4.svg)](https://ai.google.dev/)
[![PyPDF](https://img.shields.io/badge/PyPDF-5.0+-green.svg)](https://pypi.org/project/pypdf/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## 📌 Project Identity & Vision

- **Application Name:** EduMentor AI
- **Project Title:** Online Doubt-Solving Chatbot for Students
- **Category:** Generative AI • Educational Technology • Academic Mentorship
- **Target Audience:** High school students, college undergraduates, competitive exam aspirants, and independent self-learners.

### The Educational Problem
Traditional classroom and lecture environments cannot always provide instantaneous, 24/7 clarification for every academic doubt. Students often struggle when:
- Trying to understand complex mathematical derivations or abstract physical principles.
- Facing tricky numerical problems with multi-step calculations.
- Reading dense textbook chapters or lecture PDFs without interactive guidance.
- Preparing for exams without diagnostic feedback on their conceptual weak spots.

### The EduMentor AI Solution
EduMentor AI serves as a patient, world-class virtual tutor that:
1. Breaks down intimidating concepts into intuitive definitions and real-world analogies (**Learn Mode**).
2. Deconstructs numerical and coding problems step-by-step, showing every algebraic transformation and sanity check (**Solve Mode**).
3. Generates curriculum-aligned multiple-choice questions (MCQs) with instant grading and explanations (**Practice Mode**).
4. Ingests lecture notes and textbooks (PDFs) to answer queries grounded strictly in the student's study materials with exact page citations (**PDF Study Assistant**).

---

## 🚀 Key Features & Modules

### 💬 Module 1: AI Smart Doubt Solver
- **Pedagogical Intelligence:** Tailored academic persona powered by the official `google-genai` SDK and Gemini 3.8/3.7 models.
- **LaTeX Math Rendering:** Equations, calculus integrals, and physical formulas formatted with full mathematical beauty via KaTeX ($...$ and $$...$$).
- **Session Continuity:** Maintains multi-turn conversation memory, allowing students to ask natural follow-up questions.
- **Misconception Detection:** Identifies faulty premises in student queries and clarifies them before solving.
- **Export Notes:** Instant one-click export of the study conversation as formatted Markdown.

### 📚 Module 2: Subject-Specialized Mentorship
Adapts tutoring strategies, notation, and conventions across 5 core academic disciplines:
1. **Mathematics:** Theorems, calculus, linear algebra, proofs, and algebraic derivations.
2. **Physics:** SI units, free-body diagrams, conservation laws, coordinate conventions, and physical intuition.
3. **Chemistry:** Balanced chemical equations, state symbols $(s, l, g, aq)$, reaction mechanisms, and thermodynamics.
4. **Biology:** Structural vs functional analysis, cellular cascades, and Latin/Greek root word etymology.
5. **Computer Science:** Pseudocode, Python implementations, code comments, and Big-O ($O(n), O(\log n)$) complexity analysis.

### 🎯 Module 3: 3 Personalized Learning Modes
- **📖 Learn Mode:** Foundational concepts, definitions, memorable analogies, jargon glossary, and key takeaway bullets.
- **🧮 Solve Mode:** Numerical execution: Given variables $\rightarrow$ Target variable $\rightarrow$ Relevant formulas $\rightarrow$ Step-by-step math $\rightarrow$ Boxed final answer $\rightarrow$ Sanity check.
- **🎯 Practice Mode:** Custom MCQ generator with selectable topics, difficulty levels (Easy, Medium, Hard), real-time grading, diagnostic score cards, and deep explanations of both correct answers and distractor traps.

### 📄 Module 4: PDF Study Material Assistant
- **PyPDF Document Ingestion:** Upload lecture slides, chapters, or syllabus PDFs (up to 15 MB).
- **Document Health Analysis:** Displays total pages, word count, character count, and preview snippets.
- **Scanned PDF Detection:** Intelligently alerts students if an uploaded document is a scanned image-only PDF lacking digital text.
- **Grounded Answering:** Cites exact page numbers (e.g., `[Page 4]`) and explicitly disclaims topics not found in the uploaded text to prevent hallucinations.

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| **Language** | Python 3.12 | Core backend and application logic |
| **Frontend** | Streamlit (v1.40+) | Interactive, responsive web interface |
| **Generative AI** | Google Gemini API | Natural language understanding and reasoning |
| **Official AI SDK** | `google-genai` | Modern, official Google Gen AI Python SDK |
| **PDF Extraction** | `pypdf` (v5.0+) | Pure-Python PDF parsing and text extraction |
| **State Management** | Streamlit Session State | Preserves conversations, quiz answers, and uploaded doc data |
| **Config & Secrets** | `python-dotenv` | Secure API key management |

---

## 📂 Project Architecture

```
E:\EduMentor_AI\
├── .env.example               # Template for environment variables
├── .gitignore                 # Standard Python / Streamlit gitignore
├── requirements.txt           # Project dependencies
├── README.md                  # Comprehensive documentation and project guide
├── config.py                  # Global settings, subject definitions, and learning modes
├── app.py                     # Main application entry point
├── services/
│   ├── __init__.py
│   ├── gemini_service.py      # Google Gen AI SDK wrapper (chats, quizzes, grounded QA)
│   └── pdf_service.py         # PyPDF parser, metadata extractor, and scanned doc detector
├── prompts/
│   ├── __init__.py
│   ├── tutor_prompts.py       # Subject- and mode-specific pedagogical system prompts
│   └── pdf_prompts.py         # Grounded document QA prompt with page citations
├── ui/
│   ├── __init__.py
│   ├── styles.py              # Custom CSS styling (glassmorphism, badges, cards)
│   ├── components.py          # Header, sidebar settings, stats, and markdown export
│   ├── chat_tab.py            # AI Smart Doubt Solver interface
│   ├── practice_tab.py        # Practice Mode quiz interface with scoring
│   └── pdf_tab.py             # PDF Study Assistant interface
└── tests/
    ├── __init__.py
    ├── test_pdf_service.py    # Unit tests for PDF extraction and edge cases
    └── test_prompts.py        # Unit tests for prompt generation
```

---

## ⚙️ Installation & Setup Instructions

### Prerequisites
- **Python 3.12** or higher installed on your system.
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/) (free tier available).

### 1. Clone or Open the Workspace
```powershell
cd E:\EduMentor_AI
```

### 2. Create and Activate Virtual Environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
```powershell
pip install -r requirements.txt
```

### 4. Configure Your API Key (Optional in `.env`, or Enter in Sidebar)
Copy the example environment file:
```powershell
copy .env.example .env
```
Open `.env` and add your key:
```env
GEMINI_API_KEY=AIzaSyYourActualKeyHere
```
*(Alternatively, you can enter and test your API key directly in the application's sidebar at runtime).*

### 5. Launch EduMentor AI
```powershell
streamlit run app.py
```
Your browser will open automatically at `http://localhost:8501`.

---

## ☁️ Deployment on Streamlit Community Cloud

EduMentor AI is fully pre-configured for one-click deployment on [Streamlit Community Cloud](https://share.streamlit.io/):

1. **Push your code to GitHub:**
   - Commit your repository to GitHub (ensure `.env` and `.venv` remain ignored by `.gitignore`).
2. **Deploy on Streamlit Cloud:**
   - Sign in to [share.streamlit.io](https://share.streamlit.io/).
   - Click **"New app"** and select your GitHub repository and branch (`main` or `master`).
   - Set **Main file path** to: `app.py`.
   - In **Advanced settings**, Python 3.11 or 3.12 is recommended.
3. **API Key Setup (Two options):**
   - **Dashboard Entry (Default & User-Friendly):** Users can enter their own Google AI Studio Free Tier API key directly into the sidebar in their browser session. Keys remain strictly in session memory.
   - **Pre-configured Secrets (Optional):** In the Streamlit Cloud dashboard under **App Settings → Secrets**, you can optionally set:
     ```toml
     GEMINI_API_KEY = "AIzaSyYourActualKeyHere"
     ```
4. Click **Deploy!** Streamlit Community Cloud will automatically install dependencies from `requirements.txt` and launch your application.

---

## 🧪 Running Unit Tests

Run the test suite using Python's built-in `unittest`:
```powershell
.\.venv\Scripts\python.exe -m unittest discover tests
```

---

## 🔒 Security & Privacy Best Practices

- **Zero Hardcoded Secrets:** No API keys are committed to version control.
- **Client-Side Document Parsing:** PDFs are processed in-memory via PyPDF and are not uploaded to third-party databases.
- **Strict Grounding:** Document queries enforce page citations and disclaimers to prevent misinformation.

---

## Author
- **Marzuna M A

## 📜 License
This project is licensed under the MIT License.
