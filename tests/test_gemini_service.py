"""
Unit tests for EduMentor AI - Gemini AI Service & Model Configuration
"""
import unittest
from config import DEFAULT_MODEL, AVAILABLE_MODELS
from services.gemini_service import GeminiService
from google.genai.errors import APIError


class TestGeminiService(unittest.TestCase):
    """Test suite for Gemini service initialization, model config, retries, and error classification."""

    def test_default_model_is_valid(self):
        """Verify that default model is in AVAILABLE_MODELS."""
        self.assertIn(DEFAULT_MODEL, AVAILABLE_MODELS)
        self.assertEqual(AVAILABLE_MODELS[0], DEFAULT_MODEL)

    def test_no_deprecated_models_in_available_models(self):
        """Ensure no deprecated gemini-2.5, 1.5, or 1.0 models are in AVAILABLE_MODELS."""
        for m in AVAILABLE_MODELS:
            self.assertNotIn("2.5", m, f"Deprecated model found: {m}")
            self.assertNotIn("1.5", m, f"Deprecated model found: {m}")
            self.assertNotIn("1.0", m, f"Deprecated model found: {m}")

    def test_unconfigured_service_status(self):
        """Unconfigured service should report is_configured() False."""
        service = GeminiService(api_key=None)
        self.assertFalse(service.is_configured())

        valid, msg = service.validate_api_key()
        self.assertFalse(valid)
        self.assertIn("API key is missing", msg)

    def test_unconfigured_chat_fallback(self):
        """Chat without key should return helpful guidance, not raise exception."""
        service = GeminiService(api_key="")
        resp = service.generate_chat_response(messages=[{"role": "user", "content": "Hi"}])
        self.assertIn("Gemini API Key Required", resp)

    def test_unconfigured_pdf_qa_fallback(self):
        """PDF QA without key should return helpful guidance."""
        service = GeminiService(api_key="")
        resp = service.generate_pdf_qa("doc.pdf", "context", "question")
        self.assertIn("Gemini API Key Required", resp)

    def test_unconfigured_quiz_raises_value_error(self):
        """Quiz generation without key should raise clean ValueError."""
        service = GeminiService(api_key="")
        with self.assertRaises(ValueError):
            service.generate_quiz("Physics", "Mechanics")

    def test_classify_error_400_request_configuration(self):
        """400 errors should state Request Configuration Error."""
        fake_400 = APIError(400, {"error": {"message": "Invalid argument: temperature out of range"}})
        msg = GeminiService.classify_api_error(fake_400)
        self.assertIn("Request Configuration Error (400)", msg)
        self.assertIn("Invalid argument", msg)

    def test_classify_error_401_invalid_api_key(self):
        """401 errors should state Invalid API Key."""
        fake_401 = APIError(401, {"error": {"message": "API_KEY_INVALID"}})
        msg = GeminiService.classify_api_error(fake_401)
        self.assertIn("Invalid API Key (401)", msg)

    def test_classify_error_403_permission_billing(self):
        """403 errors should state Permission or Billing Issue."""
        fake_403 = APIError(403, {"error": {"message": "The caller does not have permission"}})
        msg = GeminiService.classify_api_error(fake_403)
        self.assertIn("Permission or Billing Issue (403)", msg)

    def test_classify_error_404_model_unavailable(self):
        """404 errors should state Model Not Found."""
        fake_404 = APIError(404, {"error": {"message": "models/gemini-old is not found."}})
        msg = GeminiService.classify_api_error(fake_404, model_name="gemini-old")
        self.assertIn("Model Not Found (404)", msg)
        self.assertIn("gemini-old", msg)

    def test_classify_error_429_quota(self):
        """429 errors should state Quota or Rate-Limit Issue."""
        fake_429 = APIError(429, {"error": {"message": "RESOURCE_EXHAUSTED"}})
        msg = GeminiService.classify_api_error(fake_429)
        self.assertIn("Quota or Rate-Limit Issue (429)", msg)

    def test_classify_error_503_does_not_blame_api_key(self):
        """503 errors should state Google Server Temporarily Unavailable and NOT blame API key."""
        fake_503 = APIError(503, {"error": {"code": 503, "message": "This model is currently experiencing high demand."}})
        msg = GeminiService.classify_api_error(fake_503)
        self.assertIn("Google Server Temporarily Unavailable", msg)
        self.assertIn("Your API key is valid", msg)
        self.assertNotIn("Invalid API Key", msg)

    def test_execute_with_retry_eventual_success(self):
        """Verify that execute_with_retry succeeds after transient 503 errors."""
        service = GeminiService(api_key="mock_key")
        call_count = 0

        def flaky_api_call():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise APIError(503, {"error": {"code": 503, "message": "Temporary high demand"}})
            return "SUCCESS_RESULT"

        result = service.execute_with_retry(flaky_api_call, max_retries=4, initial_delay=0.01, backoff_factor=1.5)
        self.assertEqual(result, "SUCCESS_RESULT")
        self.assertEqual(call_count, 3)

    def test_execute_with_retry_quota_429(self):
        """Verify that execute_with_retry also retries on 429 quota exhaustion."""
        service = GeminiService(api_key="mock_key")
        call_count = 0

        def flaky_quota_call():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise APIError(429, {"error": {"code": 429, "message": "RESOURCE_EXHAUSTED"}})
            return "SUCCESS_AFTER_QUOTA"

        result = service.execute_with_retry(flaky_quota_call, max_retries=4, initial_delay=0.01, backoff_factor=1.5)
        self.assertEqual(result, "SUCCESS_AFTER_QUOTA")
        self.assertEqual(call_count, 2)

    def test_analyze_response_success(self):
        """Verify analyze_response extracts valid non-empty text and diagnostics."""
        from unittest.mock import MagicMock
        fake_response = MagicMock()
        fake_response.text = "API CONNECTED"
        fake_candidate = MagicMock()
        fake_candidate.finish_reason = "STOP"
        fake_candidate.finish_message = None
        fake_part = MagicMock()
        fake_part.text = "API CONNECTED"
        fake_part.thought = False
        fake_candidate.content.parts = [fake_part]
        fake_response.candidates = [fake_candidate]
        fake_response.prompt_feedback = None

        diag = GeminiService.analyze_response(fake_response)
        self.assertEqual(diag["http_status_code"], 200)
        self.assertTrue(diag["has_candidates"])
        self.assertEqual(diag["candidate_count"], 1)
        self.assertEqual(diag["finish_reason"], "STOP")
        self.assertTrue(diag["text_available"])
        self.assertEqual(diag["extracted_text"], "API CONNECTED")

    def test_analyze_response_thought_only_diagnostics(self):
        """Verify analyze_response identifies when only thought tokens were generated without text."""
        from unittest.mock import MagicMock
        fake_response = MagicMock()
        fake_response.text = ""  # SDK filters out thought parts
        fake_candidate = MagicMock()
        fake_candidate.finish_reason = "MAX_TOKENS"
        fake_candidate.finish_message = "Budget exhausted"
        fake_part = MagicMock()
        fake_part.text = "I am thinking about answering..."
        fake_part.thought = True
        fake_candidate.content.parts = [fake_part]
        fake_response.candidates = [fake_candidate]
        fake_response.prompt_feedback = None

        diag = GeminiService.analyze_response(fake_response)
        self.assertFalse(diag["text_available"])
        self.assertEqual(diag["extracted_text"], "")
        self.assertIn("thinking tokens", diag["error_reason"])
        self.assertEqual(diag["finish_reason"], "MAX_TOKENS")

    def test_analyze_response_no_candidates(self):
        """Verify analyze_response diagnoses zero candidates."""
        from unittest.mock import MagicMock
        fake_response = MagicMock()
        fake_response.candidates = []
        fake_response.prompt_feedback = MagicMock(block_reason="SAFETY")

        diag = GeminiService.analyze_response(fake_response)
        self.assertFalse(diag["has_candidates"])
        self.assertFalse(diag["text_available"])
        self.assertIn("blocked by Google safety", diag["error_reason"])

    def test_verify_model_supports_generate_content(self):
        """Verify verify_model_supports_generate_content checks model catalog and actions."""
        from unittest.mock import MagicMock
        service = GeminiService(api_key="mock_key")
        mock_client = MagicMock()
        service.client = mock_client

        m1 = MagicMock()
        m1.name = "models/gemini-3.8-flash"
        m1.supported_actions = ["generateContent"]

        m2 = MagicMock()
        m2.name = "models/text-embedding-004"
        m2.supported_actions = ["embedContent"]

        mock_client.models.list.return_value = [m1, m2]

        is_supported, msg, available = service.verify_model_supports_generate_content("gemini-3.8-flash")
        self.assertTrue(is_supported)
        self.assertIn("gemini-3.8-flash", available)
        self.assertNotIn("text-embedding-004", available)

        # Non-existent free-tier model check
        is_supported, msg, available = service.verify_model_supports_generate_content("gemini-99.9-flash")
        self.assertFalse(is_supported)
        self.assertIn("not found in Free Tier generateContent models", msg)

        # Ineligible model check
        is_supported, msg, available = service.verify_model_supports_generate_content("gemini-nonexistent")
        self.assertFalse(is_supported)
        self.assertIn("PAID / NOT ELIGIBLE", msg)

    def test_validate_api_key_successful_connection(self):
        """Verify validate_api_key returns True when real API returns 'API CONNECTED'."""
        from unittest.mock import MagicMock
        service = GeminiService(api_key="mock_key")
        mock_client = MagicMock()
        service.client = mock_client

        m = MagicMock()
        m.name = "models/gemini-3.8-flash"
        m.supported_actions = ["generateContent"]
        mock_client.models.list.return_value = [m]

        fake_resp = MagicMock()
        fake_resp.text = "API CONNECTED"
        fake_cand = MagicMock()
        fake_cand.finish_reason = "STOP"
        fake_cand.finish_message = None
        fake_cand.content.parts = [MagicMock(text="API CONNECTED", thought=False)]
        fake_resp.candidates = [fake_cand]
        fake_resp.prompt_feedback = None

        mock_client.models.generate_content.return_value = fake_resp

        is_valid, msg = service.validate_api_key("gemini-3.8-flash")
        self.assertTrue(is_valid)
        self.assertIn("API CONNECTED", msg)
        self.assertIn("200 OK", msg)
        self.assertIn("Response Received", msg)

    def test_validate_api_key_empty_response_displays_diagnostics(self):
        """Verify validate_api_key displays full diagnostics when empty response is received."""
        from unittest.mock import MagicMock
        service = GeminiService(api_key="mock_key")
        mock_client = MagicMock()
        service.client = mock_client

        m = MagicMock()
        m.name = "models/gemini-3.8-flash"
        m.supported_actions = ["generateContent"]
        mock_client.models.list.return_value = [m]

        fake_resp = MagicMock()
        fake_resp.text = ""
        fake_cand = MagicMock()
        fake_cand.finish_reason = "MAX_TOKENS"
        fake_cand.finish_message = "Limit hit"
        fake_cand.content.parts = [MagicMock(text="Thinking...", thought=True)]
        fake_resp.candidates = [fake_cand]
        fake_resp.prompt_feedback = None

        mock_client.models.generate_content.return_value = fake_resp

        is_valid, msg = service.validate_api_key("gemini-3.8-flash")
        self.assertFalse(is_valid)
        self.assertIn("Received Empty Response from Gemini API", msg)
        self.assertIn("HTTP Status Code", msg)
        self.assertIn("finishReason", msg)
        self.assertIn("Candidates Available", msg)

    def test_is_free_tier_eligible_filters(self):
        """Verify is_free_tier_eligible accurately differentiates Free Tier vs Paid/Ineligible models."""
        # Free Tier models
        self.assertTrue(GeminiService.is_free_tier_eligible("gemini-2.0-flash"))
        self.assertTrue(GeminiService.is_free_tier_eligible("gemini-2.0-flash-lite"))
        self.assertTrue(GeminiService.is_free_tier_eligible("gemini-3.8-flash"))
        self.assertTrue(GeminiService.is_free_tier_eligible("gemini-3.7-flash"))
        self.assertTrue(GeminiService.is_free_tier_eligible("gemini-flash-latest"))
        self.assertTrue(GeminiService.is_free_tier_eligible("gemini-3.8-flash-lite"))

        # Paid / Ineligible / Non-text models
        self.assertFalse(GeminiService.is_free_tier_eligible("gemini-pro-latest"))
        self.assertFalse(GeminiService.is_free_tier_eligible("gemini-1.5-pro"))
        self.assertFalse(GeminiService.is_free_tier_eligible("gemini-3.8-pro"))
        self.assertFalse(GeminiService.is_free_tier_eligible("gemini-ultra"))
        self.assertFalse(GeminiService.is_free_tier_eligible("gemini-4-argon"))
        self.assertFalse(GeminiService.is_free_tier_eligible("text-embedding-004"))
        self.assertFalse(GeminiService.is_free_tier_eligible("imagen-3.0-generate-002"))
        self.assertFalse(GeminiService.is_free_tier_eligible("gemini-2.5-flash"))  # Retired
        self.assertFalse(GeminiService.is_free_tier_eligible("gemini-1.5-flash"))  # Deprecated

    def test_get_free_tier_models_catalog_filter(self):
        """Verify get_free_tier_models strips out paid models from API catalog."""
        from unittest.mock import MagicMock
        service = GeminiService(api_key="mock_key")
        mock_client = MagicMock()
        service.client = mock_client

        m_flash = MagicMock(name="models/gemini-3.8-flash", supported_actions=["generateContent"])
        m_flash.name = "models/gemini-3.8-flash"
        m_pro = MagicMock(name="models/gemini-pro-latest", supported_actions=["generateContent"])
        m_pro.name = "models/gemini-pro-latest"
        m_embed = MagicMock(name="models/text-embedding-004", supported_actions=["embedContent"])
        m_embed.name = "models/text-embedding-004"

        mock_client.models.list.return_value = [m_flash, m_pro, m_embed]

        free_models = service.get_free_tier_models()
        self.assertIn("gemini-3.8-flash", free_models)
        self.assertNotIn("gemini-pro-latest", free_models)
        self.assertNotIn("text-embedding-004", free_models)

    from unittest.mock import patch

    @patch('time.sleep', return_value=None)
    def test_test_single_model_503_temp_unavailable(self, mock_sleep):
        """Verify test_single_model marks 503 errors as TEMPORARILY UNAVAILABLE."""
        from unittest.mock import MagicMock
        from config import MODEL_STATUS_TEMP_UNAVAILABLE
        service = GeminiService(api_key="mock_key")
        mock_client = MagicMock()
        service.client = mock_client
        mock_client.models.generate_content.side_effect = APIError(503, {"error": {"message": "High demand"}})

        status, msg, text = service.test_single_model("gemini-3.8-flash")
        self.assertEqual(status, MODEL_STATUS_TEMP_UNAVAILABLE)
        self.assertIn("Temporarily Unavailable", msg)
        self.assertIsNone(text)

    def test_test_single_model_403_paid_ineligible(self):
        """Verify test_single_model marks 403 billing/permission errors as PAID / NOT ELIGIBLE."""
        from unittest.mock import MagicMock
        from config import MODEL_STATUS_PAID_INELIGIBLE
        service = GeminiService(api_key="mock_key")
        mock_client = MagicMock()
        service.client = mock_client
        mock_client.models.generate_content.side_effect = APIError(403, {"error": {"message": "Billing account required"}})

        status, msg, text = service.test_single_model("gemini-3.8-flash")
        self.assertEqual(status, MODEL_STATUS_PAID_INELIGIBLE)
        self.assertIn("Paid / Not Eligible", msg)
        self.assertIsNone(text)

    @patch('time.sleep', return_value=None)
    def test_execute_with_free_tier_failover(self, mock_sleep):
        """Verify execute_with_free_tier_failover automatically switches to next free-tier model on 503."""
        from unittest.mock import MagicMock
        service = GeminiService(api_key="mock_key")
        mock_client = MagicMock()
        service.client = mock_client

        # Mock get_free_tier_models to return two free-tier candidates
        service.get_free_tier_models = MagicMock(return_value=["gemini-3.8-flash", "gemini-3.7-flash"])

        def mock_call_factory(model_id: str):
            def _call():
                if model_id == "gemini-3.8-flash":
                    raise APIError(503, {"error": {"message": "High demand on 3.8"}})
                return "SUCCESS_FROM_3.7"
            return _call

        result, active_model, failover_note = service.execute_with_free_tier_failover(
            mock_call_factory,
            preferred_model="gemini-3.8-flash"
        )
        self.assertEqual(result, "SUCCESS_FROM_3.7")
        self.assertEqual(active_model, "gemini-3.7-flash")
        self.assertIsNotNone(failover_note)
        self.assertIn("Free-Tier Failover Active", failover_note)
        self.assertIn("gemini-3.7-flash", failover_note)


if __name__ == "__main__":
    unittest.main()
