"""
Unit tests for EduMentor AI - Prompts and Schemas
"""
import unittest
from prompts.tutor_prompts import get_system_prompt, get_quiz_generation_prompt
from prompts.pdf_prompts import get_pdf_qa_prompt
from config import SUBJECTS, LEARNING_MODES


class TestPrompts(unittest.TestCase):
    """Test suite for academic system and task prompts."""

    def test_all_subjects_and_modes_prompt_generation(self):
        """Verify that every subject and mode generates a non-empty, tailored prompt."""
        for subject in SUBJECTS:
            for mode in ["Learn", "Solve", "Practice"]:
                prompt = get_system_prompt(subject=subject, mode=mode)
                self.assertIn(subject, prompt)
                self.assertIn(mode, prompt)
                self.assertIn("EduMentor AI", prompt)
                self.assertIn("LaTeX", prompt)

    def test_quiz_prompt_contains_json_schema(self):
        """Verify quiz generation prompt has JSON requirements and schema."""
        quiz_p = get_quiz_generation_prompt("Physics", "Kinematics", "Medium", 3)
        self.assertIn("Kinematics", quiz_p)
        self.assertIn("Physics", quiz_p)
        self.assertIn("JSON Schema", quiz_p)
        self.assertIn('"correct_answer"', quiz_p)

    def test_pdf_grounded_prompt(self):
        """Verify PDF QA prompt enforces grounding and page citations."""
        pdf_p = get_pdf_qa_prompt(
            document_name="mechanics_lecture1.pdf",
            document_context="--- [Page 1] ---\nNewton's first law states inertia.",
            student_question="What is the first law?"
        )
        self.assertIn("mechanics_lecture1.pdf", pdf_p)
        self.assertIn("[Page X]", pdf_p)
        self.assertIn("Newton's first law", pdf_p)


if __name__ == "__main__":
    unittest.main()
