# -*- coding: utf-8 -*-
"""
EduMentor AI - Configuration and Application Constants
Premium Cyberpunk Gaming + Hacker-Inspired EdTech Platform
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Application Metadata Constants
APP_NAME = "EDUMENTOR // AI"
APP_TITLE = "EduMentor AI - Next-Gen Academic Neural Interface"
APP_TAGLINE = "Learn Smarter. Think Deeper. Master Anything."
APP_SUB_BANNER = "Next-Gen Cyberpunk Academic Neural Interface | Powered by Google Gemini"
APP_VERSION = "v2.0-CYBER"

# AI Model Configuration (Strict Free Tier Google AI Studio Models)
# Free Tier Models: Exclusively Gemini Flash / Flash-Lite models with zero billing requirements
# gemini-2.0-flash: Official stable GA model with high availability and free tier quota
DEFAULT_MODEL = "gemini-2.0-flash"
FREE_TIER_CANDIDATE_MODELS = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-flash-latest",
]
AVAILABLE_MODELS = list(FREE_TIER_CANDIDATE_MODELS)

# Official Model Status Constants (Explicit Free Tier Telemetry)
MODEL_STATUS_FREE_AVAILABLE = "FREE TIER AVAILABLE"
MODEL_STATUS_TESTING = "TESTING"
MODEL_STATUS_WORKING = "WORKING"
MODEL_STATUS_TEMP_UNAVAILABLE = "TEMPORARILY UNAVAILABLE"
MODEL_STATUS_PAID_INELIGIBLE = "PAID / NOT ELIGIBLE"

# Academic Subjects Supported (With Cyberpunk HUD Badges & Accents)
SUBJECTS = {
    "Mathematics": {
        "icon": "📐",
        "hud_code": "MATH-SYS // 01",
        "description": "Calculus, Linear Algebra, Probability, Differential Equations & Proofs",
        "neon_color": "#00E5FF",
        "glow": "rgba(0, 229, 255, 0.4)",
        "sample_prompts": [
            "Explain how the Fundamental Theorem of Calculus works with an intuitive visual example.",
            "Solve the quadratic equation: 2x² - 7x + 3 = 0 showing every intermediate algebraic step.",
            "Find the derivative of f(x) = (3x² + 2) / (x - 1) using quotient rule step by step.",
            "How do I calculate the eigenvalues and eigenvectors of a 2x2 matrix?"
        ]
    },
    "Physics": {
        "icon": "⚡",
        "hud_code": "PHYS-DYN // 02",
        "description": "Classical Mechanics, Electromagnetism, Thermodynamics & Quantum Physics",
        "neon_color": "#397BFF",
        "glow": "rgba(57, 123, 255, 0.4)",
        "sample_prompts": [
            "Explain Newton's Second Law (F = ma) and why mass acts as inertia to acceleration.",
            "A projectile is launched upward at 20 m/s at 45 degrees. Find range and max height. (g = 9.8 m/s²)",
            "What is Lenz's law and how does it demonstrate conservation of energy?",
            "Explain the difference between series and parallel RLC circuits with impedance formulas."
        ]
    },
    "Chemistry": {
        "icon": "🧪",
        "hud_code": "CHEM-RXN // 03",
        "description": "Organic Reaction Mechanisms, Stoichiometry, Thermodynamics & Orbital Bonding",
        "neon_color": "#10B981",
        "glow": "rgba(16, 185, 129, 0.4)",
        "sample_prompts": [
            "Explain SN1 vs SN2 reaction mechanisms with carbocation stability and stereochemical outcomes.",
            "Balance this redox reaction in acidic medium: MnO4⁻ + Fe²⁺ → Mn²⁺ + Fe³⁺.",
            "Explain Le Chatelier's principle and how temperature shifts affect exothermic equilibrium.",
            "Explain molecular orbital hybridization in methane (sp³) vs ethene (sp²)."
        ]
    },
    "Biology": {
        "icon": "🧬",
        "hud_code": "BIO-GEN // 04",
        "description": "Cellular Biology, Molecular Genetics, Human Physiology & Neurobiology",
        "neon_color": "#EC4899",
        "glow": "rgba(236, 72, 153, 0.4)",
        "sample_prompts": [
            "What is the step-by-step difference between Mitosis and Meiosis with chromosome counts?",
            "Explain DNA replication including Helicase, Primase, and leading vs lagging strand synthesis.",
            "How does the nephron in the human kidney filter blood and regulate osmolarity?",
            "Explain the central dogma of molecular biology: transcription, mRNA processing, and translation."
        ]
    },
    "Computer Science": {
        "icon": "💻",
        "hud_code": "CS-CORE // 05",
        "description": "Algorithms, Data Structures, Python, OOP Architecture & Big-O Optimization",
        "neon_color": "#A855F7",
        "glow": "rgba(168, 85, 247, 0.4)",
        "sample_prompts": [
            "Explain how Binary Search works and mathematically prove why its time complexity is O(log n).",
            "Write a Python function to detect a cycle in a singly linked list (Floyd's algorithm) with comments.",
            "Compare Breadth-First Search (BFS) vs Depth-First Search (DFS) with traversal queues/stacks.",
            "Explain Object-Oriented Design Principles: Encapsulation vs Abstraction with concrete Python code."
        ]
    }
}

# Learning Modes Supported
LEARNING_MODES = {
    "Learn": {
        "name": "Learn Mode",
        "hud_title": "CONCEPT DECOMPILER",
        "icon": "📖",
        "short_desc": "Foundational understanding, definitions, analogies, and key takeaways",
        "badge_class": "badge-learn",
        "accent": "#00E5FF",
        "banner": "⚡ NEURAL DECOMPILER: Breaking down complex academic topics into intuitive first principles."
    },
    "Solve": {
        "name": "Solve Mode",
        "hud_title": "ALGORITHMIC SOLVER",
        "icon": "🧮",
        "short_desc": "Step-by-step problem solving, derivations, calculations, and sanity checks",
        "badge_class": "badge-solve",
        "accent": "#397BFF",
        "banner": "🧮 TACTICAL SOLVER: Step-by-step mathematical & logical derivations with verification checks."
    },
    "Practice": {
        "name": "Practice Mode",
        "hud_title": "COMBAT ARENA",
        "icon": "🎯",
        "short_desc": "Interactive multiple-choice quizzes, scoring, and deep answer explanations",
        "badge_class": "badge-practice",
        "accent": "#A855F7",
        "banner": "🎯 TACTICAL ARENA: Active recall challenge with live diagnostics and misconception analysis."
    }
}

# PDF Document QA Limits
MAX_PDF_SIZE_MB = 15
MAX_PDF_PAGES = 100
MAX_PREVIEW_CHARS = 1200

__all__ = [
    "APP_NAME",
    "APP_TITLE",
    "APP_TAGLINE",
    "APP_SUB_BANNER",
    "APP_VERSION",
    "DEFAULT_MODEL",
    "AVAILABLE_MODELS",
    "FREE_TIER_CANDIDATE_MODELS",
    "MODEL_STATUS_FREE_AVAILABLE",
    "MODEL_STATUS_TESTING",
    "MODEL_STATUS_WORKING",
    "MODEL_STATUS_TEMP_UNAVAILABLE",
    "MODEL_STATUS_PAID_INELIGIBLE",
    "SUBJECTS",
    "LEARNING_MODES",
    "MAX_PDF_SIZE_MB",
    "MAX_PDF_PAGES",
    "MAX_PREVIEW_CHARS",
]
