"""
UI package for EduMentor AI - Cyberpunk Gaming + Hacker-Inspired EdTech Platform
"""
from .styles import get_theme_css
from .components import render_top_nav, render_hero, render_sidebar, format_chat_as_markdown
from .chat_tab import render_chat_tab
from .practice_tab import render_practice_tab
from .pdf_tab import render_pdf_tab

__all__ = [
    "get_theme_css",
    "render_top_nav",
    "render_hero",
    "render_sidebar",
    "format_chat_as_markdown",
    "render_chat_tab",
    "render_practice_tab",
    "render_pdf_tab"
]
