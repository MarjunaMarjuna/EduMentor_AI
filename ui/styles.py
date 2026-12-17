"""
EduMentor AI - Cyberpunk Gaming + Hacker-Inspired EdTech Platform Theme Styles
Supports Dark Mode (Primary Cyberpunk Hacker) and Light Mode (Futuristic Neon)
"""

def get_theme_css(theme: str = "dark") -> str:
    """
    Returns custom CSS tailored to either 'dark' (Cyberpunk Hacker)
    or 'light' (Futuristic Neon) theme.
    """
    is_dark = (theme == "dark")

    if is_dark:
        # Cyberpunk Hacker Theme Palette
        bg_primary = "#080B16"
        bg_secondary = "#10172A"
        bg_card = "#131C31"
        bg_card_translucent = "rgba(19, 28, 49, 0.85)"
        text_primary = "#F5F7FF"
        text_secondary = "#94A3B8"
        text_muted = "#64748B"
        border_color = "rgba(0, 229, 255, 0.22)"
        border_card = "rgba(57, 123, 255, 0.28)"
        neon_cyan = "#00E5FF"
        neon_blue = "#397BFF"
        neon_violet = "#A855F7"
        neon_magenta = "#EC4899"
        neon_green = "#10B981"
        glow_cyan = "rgba(0, 229, 255, 0.35)"
        glow_blue = "rgba(57, 123, 255, 0.3)"
        grid_line = "rgba(0, 229, 255, 0.04)"
        sidebar_bg = "#0B0F1D"
        input_bg = "#0D1322"
        input_border = "rgba(0, 229, 255, 0.3)"
        code_bg = "#0A0E1A"
    else:
        # Futuristic Neon Light Theme Palette
        bg_primary = "#F4F7FF"
        bg_secondary = "#FFFFFF"
        bg_card = "#FFFFFF"
        bg_card_translucent = "rgba(255, 255, 255, 0.9)"
        text_primary = "#0F172A"
        text_secondary = "#475569"
        text_muted = "#64748B"
        border_color = "rgba(37, 99, 235, 0.18)"
        border_card = "rgba(37, 99, 235, 0.15)"
        neon_cyan = "#0891B2"
        neon_blue = "#2563EB"
        neon_violet = "#7C3AED"
        neon_magenta = "#DB2777"
        neon_green = "#059669"
        glow_cyan = "rgba(8, 145, 178, 0.2)"
        glow_blue = "rgba(37, 99, 235, 0.15)"
        grid_line = "rgba(37, 99, 235, 0.04)"
        sidebar_bg = "#F8FAFF"
        input_bg = "#FFFFFF"
        input_border = "rgba(37, 99, 235, 0.25)"
        code_bg = "#F1F5F9"

    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {{
    --bg-primary: {bg_primary};
    --bg-secondary: {bg_secondary};
    --bg-card: {bg_card};
    --text-primary: {text_primary};
    --text-secondary: {text_secondary};
    --neon-cyan: {neon_cyan};
    --neon-blue: {neon_blue};
    --neon-violet: {neon_violet};
    --neon-magenta: {neon_magenta};
    --neon-green: {neon_green};
    --glow-cyan: {glow_cyan};
    --border-color: {border_color};
    --border-card: {border_card};
}}

/* Base Page Styling with Digital Grid */
html, body, [data-testid="stAppViewContainer"] {{
    background-color: {bg_primary} !important;
    color: {text_primary} !important;
    font-family: 'Plus Jakarta Sans', -apple-system, sans-serif;
    background-image: 
        linear-gradient({grid_line} 1px, transparent 1px),
        linear-gradient(90deg, {grid_line} 1px, transparent 1px);
    background-size: 32px 32px;
    background-attachment: fixed;
}}

/* Header removal & clean spacing */
[data-testid="stHeader"] {{
    background: transparent !important;
}}
.block-container {{
    padding-top: 1rem !important;
    padding-bottom: 3.5rem !important;
    max-width: 1240px;
}}

/* Futuristic Typography */
h1, h2, h3, h4, .cyber-font {{
    font-family: 'Chakra Petch', sans-serif !important;
    letter-spacing: 0.02em;
    color: {text_primary} !important;
}}
code, pre, .mono-font {{
    font-family: 'JetBrains Mono', monospace !important;
}}

/* Top Navigation Bar */
.cyber-top-nav {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.75rem 1.4rem;
    background: {bg_card_translucent};
    backdrop-filter: blur(12px);
    border: 1px solid {border_color};
    border-radius: 12px;
    margin-bottom: 1.2rem;
    box-shadow: 0 4px 20px {glow_cyan};
}}

.cyber-brand {{
    display: flex;
    align-items: center;
    gap: 0.75rem;
}}
.cyber-logo-icon {{
    font-size: 1.6rem;
    filter: drop-shadow(0 0 8px {neon_cyan});
}}
.cyber-logo-text {{
    font-family: 'Chakra Petch', sans-serif;
    font-size: 1.35rem;
    font-weight: 700;
    color: {text_primary};
    letter-spacing: 0.06em;
}}
.cyber-tagline {{
    font-size: 0.8rem;
    color: {neon_cyan};
    letter-spacing: 0.04em;
    font-weight: 600;
    text-transform: uppercase;
}}

/* Status HUD Pill */
.hud-status-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.3rem 0.8rem;
    border-radius: 9999px;
    font-size: 0.78rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    border: 1px solid {border_color};
    background: {bg_secondary};
}}
.hud-pulse-dot {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: {neon_green};
    box-shadow: 0 0 8px {neon_green};
    animation: cyberPulse 2s infinite ease-in-out;
}}
.hud-pulse-dot-warn {{
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background-color: {neon_magenta};
    box-shadow: 0 0 8px {neon_magenta};
    animation: cyberPulse 1.5s infinite ease-in-out;
}}
@keyframes cyberPulse {{
    0%, 100% {{ transform: scale(1); opacity: 1; }}
    50% {{ transform: scale(1.3); opacity: 0.55; }}
}}

/* Hero Section */
.cyber-hero {{
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, {bg_secondary} 0%, {bg_card} 60%, {bg_primary} 100%);
    border: 1px solid {border_color};
    border-radius: 16px;
    padding: 1.8rem 2.2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 10px 30px {glow_cyan};
}}
.cyber-hero::after {{
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, {neon_cyan}, {neon_violet}, transparent);
}}
.hero-title {{
    font-size: 2.2rem;
    font-weight: 800;
    margin-bottom: 0.4rem;
    background: linear-gradient(90deg, {text_primary} 30%, {neon_cyan} 70%, {neon_violet} 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    display: inline-block;
}}
.hero-sub {{
    font-size: 1.05rem;
    color: {text_secondary};
    font-weight: 500;
    max-width: 800px;
    line-height: 1.5;
}}

/* Feature Showcase Cards (Dashboard) */
.feature-grid {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1.2rem;
    margin-bottom: 1.5rem;
}}
.feature-card {{
    background: {bg_card};
    border: 1px solid {border_card};
    border-radius: 14px;
    padding: 1.3rem;
    position: relative;
    transition: all 0.28s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08);
}}
.feature-card:hover {{
    transform: translateY(-4px);
    border-color: {neon_cyan};
    box-shadow: 0 8px 25px {glow_cyan};
}}
.feature-card-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.75rem;
}}
.feature-icon {{
    font-size: 1.8rem;
    padding: 0.4rem;
    border-radius: 10px;
    background: {bg_secondary};
    border: 1px solid {border_color};
}}
.feature-hud-tag {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    color: {neon_cyan};
    background: {bg_primary};
    padding: 2px 7px;
    border-radius: 4px;
    border: 1px solid {border_color};
}}
.feature-title {{
    font-size: 1.15rem;
    font-weight: 700;
    color: {text_primary};
    margin-bottom: 0.35rem;
}}
.feature-desc {{
    font-size: 0.86rem;
    color: {text_secondary};
    line-height: 1.45;
}}

/* Mode Banner */
.mode-banner {{
    background: {bg_card};
    border: 1px solid {border_color};
    border-left: 4px solid {neon_cyan};
    padding: 0.85rem 1.2rem;
    border-radius: 10px;
    margin-bottom: 1.2rem;
    display: flex;
    align-items: center;
    gap: 0.6rem;
    flex-wrap: wrap;
    box-shadow: 0 4px 14px {glow_cyan};
}}

/* Cyber Badges */
.badge-pill {{
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    padding: 0.25rem 0.85rem;
    border-radius: 9999px;
    font-size: 0.8rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}}
.badge-learn {{
    background: rgba(0, 229, 255, 0.12);
    color: {neon_cyan};
    border: 1px solid {neon_cyan};
}}
.badge-solve {{
    background: rgba(57, 123, 255, 0.15);
    color: {neon_blue};
    border: 1px solid {neon_blue};
}}
.badge-practice {{
    background: rgba(168, 85, 247, 0.15);
    color: {neon_violet};
    border: 1px solid {neon_violet};
}}
.badge-subject {{
    background: {bg_secondary};
    color: {text_primary};
    border: 1px solid {border_card};
}}

/* Hacker Sidebar Styling */
[data-testid="stSidebar"] {{
    background-color: {sidebar_bg} !important;
    border-right: 1px solid {border_color} !important;
}}
[data-testid="stSidebar"] hr {{
    border-color: {border_color} !important;
}}
.sidebar-header-box {{
    padding: 0.9rem;
    background: {bg_card};
    border: 1px solid {border_color};
    border-radius: 10px;
    margin-bottom: 1rem;
    text-align: center;
    box-shadow: 0 2px 10px {glow_cyan};
}}

/* Streamlit Native Inputs / Controls Styling */
.stTextInput>div>div>input, .stSelectbox>div>div, .stTextArea textarea {{
    background-color: {input_bg} !important;
    color: {text_primary} !important;
    border: 1px solid {input_border} !important;
    border-radius: 8px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}}
.stTextInput>div>div>input:focus, .stSelectbox>div>div:focus, .stTextArea textarea:focus {{
    border-color: {neon_cyan} !important;
    box-shadow: 0 0 10px {glow_cyan} !important;
}}

/* Cyber Buttons */
.stButton>button {{
    background: linear-gradient(135deg, {bg_secondary} 0%, {bg_card} 100%) !important;
    color: {text_primary} !important;
    border: 1px solid {border_color} !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-family: 'Chakra Petch', sans-serif !important;
    letter-spacing: 0.03em !important;
    transition: all 0.22s ease-in-out !important;
}}
.stButton>button:hover {{
    border-color: {neon_cyan} !important;
    box-shadow: 0 0 16px {glow_cyan} !important;
    transform: translateY(-1px) !important;
    color: {neon_cyan} !important;
}}
/* Primary Button */
.stButton>button[kind="primary"], .stButton>button[data-testid="stBaseButton-primary"] {{
    background: linear-gradient(135deg, #0284c7 0%, #2563eb 50%, #7c3aed 100%) !important;
    color: #FFFFFF !important;
    border: 1px solid {neon_cyan} !important;
    box-shadow: 0 4px 15px {glow_cyan} !important;
}}
.stButton>button[kind="primary"]:hover {{
    box-shadow: 0 0 24px {glow_cyan} !important;
    color: #FFFFFF !important;
}}

/* Chat Message Containers */
[data-testid="stChatMessage"] {{
    background-color: {bg_card} !important;
    border: 1px solid {border_card} !important;
    border-radius: 12px !important;
    padding: 1rem 1.25rem !important;
    margin-bottom: 0.9rem !important;
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05) !important;
}}

/* Tabs Styling */
.stTabs [data-baseweb="tab-list"] {{
    gap: 0.6rem;
    border-bottom: 1px solid {border_color} !important;
    padding-bottom: 0.35rem;
}}
.stTabs [data-baseweb="tab"] {{
    background: {bg_card} !important;
    border: 1px solid {border_color} !important;
    border-radius: 8px 8px 0 0 !important;
    color: {text_secondary} !important;
    font-family: 'Chakra Petch', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.1rem !important;
    transition: all 0.2s ease !important;
}}
.stTabs [data-baseweb="tab"]:hover {{
    color: {neon_cyan} !important;
    border-color: {neon_cyan} !important;
}}
.stTabs [aria-selected="true"] {{
    background: linear-gradient(180deg, {bg_secondary} 0%, {bg_card} 100%) !important;
    border-color: {neon_cyan} !important;
    border-bottom-color: transparent !important;
    color: {neon_cyan} !important;
    box-shadow: 0 -4px 12px {glow_cyan} !important;
}}

/* Stat & Telemetry Cards */
.stat-card {{
    background: {bg_card};
    border: 1px solid {border_card};
    border-radius: 12px;
    padding: 1.1rem;
    text-align: center;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
    position: relative;
    overflow: hidden;
}}
.stat-card::before {{
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 2px;
    background: linear-gradient(90deg, {neon_cyan}, {neon_violet});
}}
.stat-value {{
    font-family: 'Chakra Petch', sans-serif;
    font-size: 1.8rem;
    font-weight: 700;
    color: {neon_cyan};
}}
.stat-label {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    color: {text_secondary};
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-top: 0.25rem;
}}

/* Quiz Card & Evaluation Boxes */
.quiz-question-card {{
    background: {bg_card};
    border: 1px solid {border_color};
    border-radius: 12px;
    padding: 1.4rem;
    margin-bottom: 1.2rem;
    box-shadow: 0 4px 15px rgba(0,0,0,0.04);
}}
.quiz-correct-box {{
    background-color: rgba(16, 185, 129, 0.12);
    border: 1px solid {neon_green};
    color: {neon_green};
    padding: 0.85rem 1.1rem;
    border-radius: 8px;
    margin-top: 0.6rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.9rem;
}}
.quiz-incorrect-box {{
    background-color: rgba(236, 72, 153, 0.12);
    border: 1px solid {neon_magenta};
    color: {neon_magenta};
    padding: 0.85rem 1.1rem;
    border-radius: 8px;
    margin-top: 0.6rem;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.9rem;
}}

/* Expanders */
[data-testid="stExpander"] {{
    background-color: {bg_card} !important;
    border: 1px solid {border_color} !important;
    border-radius: 10px !important;
    margin-bottom: 0.8rem;
}}
</style>
"""
    return css
