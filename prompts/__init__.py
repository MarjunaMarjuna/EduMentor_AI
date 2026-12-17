"""
Prompts package for EduMentor AI
"""
from .tutor_prompts import get_system_prompt, get_quiz_generation_prompt
from .pdf_prompts import get_pdf_qa_prompt

__all__ = ["get_system_prompt", "get_quiz_generation_prompt", "get_pdf_qa_prompt"]
