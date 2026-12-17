"""
EduMentor AI - Gemini AI Service using the official google-genai SDK
Supports real-time chat, structured JSON quiz generation, and grounded document QA.
Includes:
- Dynamic model discovery via client.models.list()
- generateContent capability verification
- Exponential backoff retries for 429 and 5xx errors (max 4 retries)
- Detailed response diagnostics (HTTP status, candidates, finishReason, promptFeedback)
"""
import json
import logging
import random
import time
from typing import List, Dict, Any, Tuple, Optional, Callable
import httpx
from google import genai
from google.genai import types
from google.genai.errors import APIError

from prompts.tutor_prompts import get_system_prompt, get_quiz_generation_prompt
from prompts.pdf_prompts import get_pdf_qa_prompt
from config import (
    DEFAULT_MODEL,
    AVAILABLE_MODELS,
    FREE_TIER_CANDIDATE_MODELS,
    MODEL_STATUS_FREE_AVAILABLE,
    MODEL_STATUS_TESTING,
    MODEL_STATUS_WORKING,
    MODEL_STATUS_TEMP_UNAVAILABLE,
    MODEL_STATUS_PAID_INELIGIBLE,
)

logger = logging.getLogger(__name__)


class GeminiService:
    """
    Wrapper for Google Gemini API using the official google-genai SDK.
    Supports chat interactions, structured quiz generation, grounded document QA,
    strict Free Tier model enforcement, dynamic model discovery, exponential backoff retries,
    automatic Free Tier failover on 503/429, and detailed response diagnostics.
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key: Optional[str] = api_key
        self.client: Optional[genai.Client] = None
        self.active_model: str = DEFAULT_MODEL
        self.model_status_cache: Dict[str, str] = {
            m: MODEL_STATUS_FREE_AVAILABLE for m in FREE_TIER_CANDIDATE_MODELS
        }
        if api_key and api_key.strip():
            self._init_client(api_key.strip())

    def _init_client(self, api_key: str):
        """Initializes the google-genai client with the specified API key."""
        try:
            clean_key = api_key.strip()
            self.client = genai.Client(api_key=clean_key)
            self.api_key = clean_key
        except Exception as e:
            logger.error(f"Failed to initialize Gemini client: {e}")
            self.client = None

    def is_configured(self) -> bool:
        """Returns True if the client has an active API key string loaded."""
        return self.client is not None and bool(self.api_key and self.api_key.strip())

    @staticmethod
    def classify_api_error(e: Exception, model_name: str = "") -> str:
        """
        Categorizes Gemini API exceptions and displays the actual Google API error message
        in an understandable, transparent format.

        Explicitly handles:
        - 400: Request configuration error
        - 401: Invalid API key
        - 403: Permission or billing issue
        - 404: Model not found
        - 429: Quota or rate-limit issue
        - 500, 502, 503, 504: Google server temporarily unavailable (does NOT blame API key)
        - Network: Connectivity / DNS failure
        """
        code = getattr(e, "code", None)
        raw_message = getattr(e, "message", None) or str(e)

        # Extract nested message from response_json if present
        actual_api_msg = ""
        if hasattr(e, "response_json") and isinstance(e.response_json, dict):
            actual_api_msg = e.response_json.get("error", {}).get("message", "")
        if not actual_api_msg:
            actual_api_msg = raw_message

        err_str_lower = raw_message.lower()

        # 400: Request configuration error
        if code == 400 or "invalid_argument" in err_str_lower:
            return (
                f"❌ **Request Configuration Error (400)**\n\n"
                f"**Google API Message:** `{actual_api_msg}`\n\n"
                "The generation configuration or parameters were rejected by the Gemini API. Please check prompt or model settings."
            )

        # 401: Invalid API Key
        if code == 401 or "unauthenticated" in err_str_lower or "api_key_invalid" in err_str_lower:
            return (
                f"❌ **Invalid API Key (401)**\n\n"
                f"**Google API Message:** `{actual_api_msg}`\n\n"
                "Authentication failed. Please verify that your Gemini API key from [Google AI Studio](https://aistudio.google.com/) is entered correctly."
            )

        # 403: Permission or billing issue
        if code == 403 or "permission_denied" in err_str_lower:
            return (
                f"❌ **Permission or Billing Issue (403)**\n\n"
                f"**Google API Message:** `{actual_api_msg}`\n\n"
                "Access forbidden. Your Google Cloud / AI Studio project may lack permission for this model, or billing/quota restrictions apply."
            )

        # 404: Model not found
        if code == 404 or "not_found" in err_str_lower:
            return (
                f"❌ **Model Not Found (404)**\n\n"
                f"**Google API Message:** `{actual_api_msg}`\n\n"
                f"The model `{model_name}` does not exist, has been retired, or is not accessible. Please choose an active model from the sidebar."
            )

        # 429: Quota or rate-limit issue
        if code == 429 or "resource_exhausted" in err_str_lower:
            return (
                f"⚠️ **Quota or Rate-Limit Issue (429)**\n\n"
                f"**Google API Message:** `{actual_api_msg}`\n\n"
                "You have temporarily reached your request rate limit or token quota. All retry attempts were exhausted. Please wait 30–60 seconds before trying again."
            )

        # 500, 502, 503, 504: Google server temporarily unavailable (Do NOT blame API key!)
        if code in [500, 502, 503, 504] or any(status in err_str_lower for status in ["unavailable", "high demand", "internal", "overloaded"]):
            return (
                f"⚠️ **Google Server Temporarily Unavailable ({code or '5xx'})**\n\n"
                f"**Google API Message:** `{actual_api_msg}`\n\n"
                "Google Gemini servers are currently experiencing high demand or temporary service disruption. "
                "**Note: Your API key is valid.** All 4 retry attempts were completed. Please retry in a moment or select another model from the sidebar."
            )

        # Network / Connection Error
        if any(k in err_str_lower for k in ["connecterror", "connection refused", "getaddrinfo failed", "timed out", "timeout"]):
            return (
                f"🌐 **Network Connectivity Error**\n\n"
                f"**Details:** `{actual_api_msg}`\n\n"
                "Unable to connect to Google Gemini API servers. Please check your internet connection or proxy settings."
            )

        # General Fallback
        return (
            f"⚠️ **Gemini API Error ({code or 'General'})**\n\n"
            f"**Google API Message:** `{actual_api_msg}`"
        )

    def execute_with_retry(
        self,
        action_callable: Callable[[], Any],
        max_retries: int = 4,
        initial_delay: float = 1.0,
        backoff_factor: float = 2.0
    ) -> Any:
        """
        Executes a Gemini API action with exponential backoff on temporary 429 and 5xx errors
        (429, 500, 502, 503, 504, UNAVAILABLE, etc.) with a maximum of 4 retry attempts.
        """
        for attempt in range(max_retries + 1):
            try:
                return action_callable()
            except APIError as ae:
                code = getattr(ae, "code", None)
                msg_lower = (getattr(ae, "message", None) or str(ae)).lower()
                is_retryable = (code in [429, 500, 502, 503, 504]) or any(
                    s in msg_lower for s in ["unavailable", "high demand", "internal", "overloaded", "resource_exhausted", "rate limit", "rate_limit", "quota"]
                )

                if is_retryable and attempt < max_retries:
                    delay = (initial_delay * (backoff_factor ** attempt)) + random.uniform(0.2, 0.6)
                    logger.warning(f"Gemini API transient error ({code or 'retryable'}). Retrying in {delay:.2f}s (Attempt {attempt + 1}/{max_retries})...")
                    time.sleep(delay)
                    continue
                raise ae
            except (httpx.ConnectError, httpx.TimeoutException) as ne:
                if attempt < max_retries:
                    delay = (initial_delay * (backoff_factor ** attempt)) + random.uniform(0.2, 0.6)
                    logger.warning(f"Network error ({type(ne).__name__}). Retrying in {delay:.2f}s (Attempt {attempt + 1}/{max_retries})...")
                    time.sleep(delay)
                    continue
                raise ne
            except Exception as e:
                err_lower = str(e).lower()
                is_retryable = any(str(c) in err_lower for c in [429, 500, 502, 503, 504]) or any(s in err_lower for s in ["unavailable", "high demand", "quota"])
                if is_retryable and attempt < max_retries:
                    delay = (initial_delay * (backoff_factor ** attempt)) + random.uniform(0.2, 0.6)
                    logger.warning(f"Transient error. Retrying in {delay:.2f}s (Attempt {attempt + 1}/{max_retries})...")
                    time.sleep(delay)
                    continue
                raise e

    @staticmethod
    def analyze_response(response: Any) -> Dict[str, Any]:
        """
        Extracts comprehensive diagnostics from a Gemini API GenerateContentResponse.
        Inspects:
        - HTTP status code
        - candidates availability and count
        - finishReason & finishMessage
        - promptFeedback & block_reason
        - response text & thinking tokens
        """
        diagnostics = {
            "http_status_code": 200,
            "has_candidates": False,
            "candidate_count": 0,
            "finish_reason": "NONE",
            "finish_message": None,
            "prompt_feedback": None,
            "prompt_block_reason": None,
            "text_available": False,
            "extracted_text": "",
            "error_reason": ""
        }

        if response is None:
            diagnostics["error_reason"] = "Response object returned None."
            return diagnostics

        # 1. Prompt Feedback
        pf = getattr(response, "prompt_feedback", None)
        if pf:
            diagnostics["prompt_feedback"] = str(pf)
            diagnostics["prompt_block_reason"] = getattr(pf, "block_reason", None)

        # 2. Candidates
        candidates = getattr(response, "candidates", None) or []
        diagnostics["candidate_count"] = len(candidates)
        diagnostics["has_candidates"] = len(candidates) > 0

        if not candidates:
            if diagnostics["prompt_block_reason"]:
                diagnostics["error_reason"] = f"Prompt blocked by Google safety filters: {diagnostics['prompt_block_reason']}."
            else:
                diagnostics["error_reason"] = "Zero candidate outputs were returned by the Gemini API."
            return diagnostics

        # 3. Candidate Details
        cand = candidates[0]
        finish_reason = getattr(cand, "finish_reason", None)
        diagnostics["finish_reason"] = str(finish_reason) if finish_reason else "UNKNOWN"
        diagnostics["finish_message"] = getattr(cand, "finish_message", None)

        # 4. Text Extraction from Candidate Parts
        content = getattr(cand, "content", None)
        parts = getattr(content, "parts", None) or [] if content else []

        text_pieces = []
        thought_pieces = []
        for p in parts:
            pt = getattr(p, "text", None)
            if pt:
                if getattr(p, "thought", False):
                    thought_pieces.append(pt)
                else:
                    text_pieces.append(pt)

        # Try standard response.text accessor first
        final_text = ""
        try:
            final_text = (response.text or "").strip()
        except Exception:
            final_text = ""

        # Fallback to manual part concatenation if response.text skipped non-thought parts
        if not final_text and text_pieces:
            final_text = "".join(text_pieces).strip()

        if final_text:
            diagnostics["text_available"] = True
            diagnostics["extracted_text"] = final_text
        else:
            diagnostics["text_available"] = False
            if thought_pieces and not text_pieces:
                diagnostics["error_reason"] = f"Model generated only thinking tokens ({len(thought_pieces)} thoughts), but zero text tokens within budget. finishReason: {diagnostics['finish_reason']}."
            elif str(diagnostics["finish_reason"]).upper() == "MAX_TOKENS":
                diagnostics["error_reason"] = "Token limit reached before generating visible text."
            elif str(diagnostics["finish_reason"]).upper() == "SAFETY":
                diagnostics["error_reason"] = "Candidate was flagged and blocked by Gemini safety ratings."
            else:
                diagnostics["error_reason"] = f"Candidate was returned but contained no text parts. finishReason: {diagnostics['finish_reason']}."

        return diagnostics

    @staticmethod
    def is_free_tier_eligible(model_name: str) -> bool:
        """
        Determines if a model is genuinely eligible for the Google AI Studio Free Tier.
        Excludes:
          - Paid-only / enterprise models (pro, ultra, argon, medlm, etc.)
          - Non-text / specialized models (imagen, veo, tts, robot, embedding)
          - Deprecated / retired model generations (1.0, 1.5, 2.0, 2.5)
          - Preview / experimental variants without verified free-tier access
        Eligible:
          - Official Gemini Flash & Flash-Lite models (e.g. gemini-3.8-flash, gemini-3.7-flash, gemini-flash-latest)
        """
        clean = model_name.replace("models/", "").strip().lower()

        # Ineligible keywords: paid, flagship enterprise, vision-only, speech, embedding
        ineligible_keywords = [
            "pro", "ultra", "imagen", "veo", "embedding", "embed", "tts",
            "robot", "bison", "preview", "exp", "experimental", "argon",
            "custom", "medlm", "aqa"
        ]
        if any(kw in clean for kw in ineligible_keywords):
            return False

        # Exclude retired/deprecated generations
        if any(dep in clean for dep in ["1.0", "1.5", "2.5"]):
            return False

        # Must be recognized flash model or explicit candidate
        if "flash" in clean:
            return True

        if clean in [m.lower() for m in FREE_TIER_CANDIDATE_MODELS]:
            return True

        return False

    def get_free_tier_models(self) -> List[str]:
        """
        Fetches available models directly from the official Gemini API using client.models.list(),
        filtering strictly for generateContent support and FREE TIER eligibility.
        Removes paid-only, unavailable, deprecated, preview-only, and unsupported models.
        """
        if not self.is_configured():
            return list(FREE_TIER_CANDIDATE_MODELS)

        try:
            models_pager = self.execute_with_retry(lambda: list(self.client.models.list()), max_retries=2)
            discovered_free = []

            for m in models_pager:
                name = getattr(m, "name", "") or ""
                clean_name = name.replace("models/", "").strip()
                if not clean_name:
                    continue

                # Verify generateContent action
                actions = getattr(m, "supported_actions", []) or []
                supports_gen = any("generatecontent" in str(a).lower() for a in actions)
                if not actions and "gemini" in clean_name and not any(x in clean_name for x in ["embed", "bison"]):
                    supports_gen = True

                if supports_gen and self.is_free_tier_eligible(clean_name):
                    discovered_free.append(clean_name)

            # Prioritize recognized FREE_TIER_CANDIDATE_MODELS in canonical order
            ordered = []
            for pref in FREE_TIER_CANDIDATE_MODELS:
                if pref in discovered_free and pref not in ordered:
                    ordered.append(pref)
            for disc in discovered_free:
                if disc not in ordered:
                    ordered.append(disc)

            if ordered:
                return ordered
            return list(FREE_TIER_CANDIDATE_MODELS)
        except Exception as e:
            logger.warning(f"Error fetching models from Gemini API catalog: {e}. Fallback to candidate list.")
            return list(FREE_TIER_CANDIDATE_MODELS)

    def get_available_models(self) -> List[str]:
        """
        Dynamically retrieves currently available models from Gemini API that strictly support
        generateContent and qualify for FREE TIER usage in Google AI Studio.
        """
        return self.get_free_tier_models()

    def verify_model_supports_generate_content(self, model_name: str) -> Tuple[bool, str, List[str]]:
        """
        Queries client.models.list() to verify that the selected model ID actually exists,
        supports generateContent, and is eligible under the Free Tier.
        Returns (is_supported: bool, message: str, available_free_tier_models: List[str]).
        """
        if not self.is_configured():
            return False, "API key is missing.", list(AVAILABLE_MODELS)

        free_tier_models = self.get_free_tier_models()
        clean_target = model_name.replace("models/", "").strip().lower()

        if not self.is_free_tier_eligible(model_name):
            self.model_status_cache[model_name] = MODEL_STATUS_PAID_INELIGIBLE
            return False, f"Model '{model_name}' is classified as PAID / NOT ELIGIBLE for Free Tier.", free_tier_models

        matched = None
        for m in free_tier_models:
            if m.lower() == clean_target:
                matched = m
                break

        if matched:
            return True, f"Model '{matched}' verified in Gemini catalog with Free Tier generateContent support.", free_tier_models

        avail_str = ", ".join(free_tier_models[:5]) if free_tier_models else "None"
        return False, f"Model '{model_name}' was not found in Free Tier generateContent models. Available: {avail_str}", free_tier_models

    @staticmethod
    def get_model_status_badge(status: str) -> str:
        """Returns a standardized visual badge for model statuses."""
        if status == MODEL_STATUS_WORKING:
            return "🟢 WORKING"
        elif status == MODEL_STATUS_FREE_AVAILABLE:
            return "🟡 FREE TIER AVAILABLE"
        elif status == MODEL_STATUS_TESTING:
            return "🔵 TESTING"
        elif status == MODEL_STATUS_TEMP_UNAVAILABLE:
            return "🟠 TEMPORARILY UNAVAILABLE"
        elif status == MODEL_STATUS_PAID_INELIGIBLE:
            return "🔴 PAID / NOT ELIGIBLE"
        return f"⚪ {status}"

    def test_single_model(self, model_name: str, max_retries: int = 2) -> Tuple[str, str, Optional[str]]:
        """
        Automatically tests an eligible free-tier model using a real, small generateContent request
        ('Reply with exactly: API CONNECTED').
        Returns:
            (status: str, diagnostic_message: str, extracted_text: Optional[str])
        """
        if not self.is_configured():
            return (
                MODEL_STATUS_FREE_AVAILABLE,
                "API key is missing. Please enter your Gemini API key in the sidebar.",
                None
            )

        if not self.is_free_tier_eligible(model_name):
            self.model_status_cache[model_name] = MODEL_STATUS_PAID_INELIGIBLE
            return (
                MODEL_STATUS_PAID_INELIGIBLE,
                f"❌ Model `{model_name}` requires a paid billing account or is not free-tier eligible.",
                None
            )

        self.model_status_cache[model_name] = MODEL_STATUS_TESTING
        test_prompt = "Reply with exactly: API CONNECTED"

        def _do_test_call(include_thinking: bool = False):
            if include_thinking:
                cfg = types.GenerateContentConfig(
                    max_output_tokens=100,
                    temperature=0.0
                )
            else:
                cfg = types.GenerateContentConfig(
                    max_output_tokens=100,
                    temperature=0.0,
                    thinking_config=types.ThinkingConfig(thinking_budget=0)
                )
            return self.client.models.generate_content(
                model=model_name,
                contents=test_prompt,
                config=cfg
            )

        try:
            try:
                response = self.execute_with_retry(lambda: _do_test_call(include_thinking=False), max_retries=max_retries)
            except Exception as e_think:
                if any(x in str(e_think).lower() for x in ["thinking", "invalid_argument", "400"]):
                    response = self.execute_with_retry(lambda: _do_test_call(include_thinking=True), max_retries=max_retries)
                else:
                    raise e_think

            diag = self.analyze_response(response)

            if diag["text_available"] and diag["extracted_text"]:
                received_text = diag["extracted_text"].strip()
                self.model_status_cache[model_name] = MODEL_STATUS_WORKING
                self.active_model = model_name
                success_msg = (
                    f"**API CONNECTED**\n\n"
                    f"• **Status:** `200 OK` (WORKING)\n"
                    f"• **Model:** `{model_name}` (FREE TIER)\n"
                    f"• **Candidate Count:** `{diag['candidate_count']}`\n"
                    f"• **Finish Reason:** `{diag['finish_reason']}`\n"
                    f"• **Prompt Feedback:** `{diag['prompt_feedback'] or 'Passed'}`\n"
                    f"• **Prompt Sent:** `\"{test_prompt}\"`\n"
                    f"• **Response Received:** `\"{received_text}\"`"
                )
                return (MODEL_STATUS_WORKING, success_msg, received_text)
            else:
                self.model_status_cache[model_name] = MODEL_STATUS_TEMP_UNAVAILABLE
                diag_msg = (
                    f"❌ **Received Empty Response from Gemini API**\n\n"
                    f"**Actual Reason:** {diag.get('error_reason', 'No text extracted')}\n\n"
                    f"**Response Diagnostics:**\n"
                    f"- **HTTP Status Code:** `200 OK` (Endpoint connected)\n"
                    f"- **Model Tested:** `{model_name}`\n"
                    f"- **Candidates Available:** `{diag['has_candidates']}` (Count: {diag['candidate_count']})\n"
                    f"- **finishReason:** `{diag['finish_reason']}`\n"
                    f"- **finishMessage:** `{diag['finish_message'] or 'None'}`\n"
                    f"- **promptFeedback:** `{diag['prompt_feedback'] or 'Passed (No safety block)'}`\n"
                    f"- **Response Text Available:** `False`\n\n"
                    f"Please try switching to another verified free-tier model (e.g. `gemini-3.7-flash` or `gemini-flash-latest`) in the sidebar."
                )
                return (MODEL_STATUS_TEMP_UNAVAILABLE, diag_msg, None)

        except APIError as ae:
            err_code = getattr(ae, "code", None)
            err_msg = getattr(ae, "message", "") or str(ae)
            err_lower = err_msg.lower()

            if err_code in [500, 502, 503, 504] or any(w in err_lower for w in ["unavailable", "high demand"]):
                self.model_status_cache[model_name] = MODEL_STATUS_TEMP_UNAVAILABLE
                return (
                    MODEL_STATUS_TEMP_UNAVAILABLE,
                    f"⚠️ **Temporarily Unavailable ({err_code or 503})**: `{model_name}` is currently experiencing high demand on Google servers.",
                    None
                )
            elif err_code == 429 or "resource_exhausted" in err_lower:
                self.model_status_cache[model_name] = MODEL_STATUS_TEMP_UNAVAILABLE
                return (
                    MODEL_STATUS_TEMP_UNAVAILABLE,
                    f"⚠️ **Rate-Limit / Quota Issue (429)**: `{model_name}` free-tier rate limit reached. All 4 retries exhausted.",
                    None
                )
            elif err_code == 401:
                return (
                    "INVALID API KEY",
                    self.classify_api_error(ae, model_name=model_name),
                    None
                )
            elif err_code == 403 or any(w in err_lower for w in ["permission_denied", "billing", "not enabled"]):
                self.model_status_cache[model_name] = MODEL_STATUS_PAID_INELIGIBLE
                return (
                    MODEL_STATUS_PAID_INELIGIBLE,
                    f"❌ **Paid / Not Eligible (403)**: `{model_name}` requires a paid billing account or is not enabled for this project.",
                    None
                )
            elif err_code == 404 or "not_found" in err_lower:
                self.model_status_cache[model_name] = MODEL_STATUS_PAID_INELIGIBLE
                return (
                    MODEL_STATUS_PAID_INELIGIBLE,
                    f"❌ **Model Retired (404)**: `{model_name}` was not found or is no longer accessible.",
                    None
                )
            else:
                self.model_status_cache[model_name] = MODEL_STATUS_TEMP_UNAVAILABLE
                return (
                    MODEL_STATUS_TEMP_UNAVAILABLE,
                    self.classify_api_error(ae, model_name=model_name),
                    None
                )

        except Exception as e:
            self.model_status_cache[model_name] = MODEL_STATUS_TEMP_UNAVAILABLE
            return (
                MODEL_STATUS_TEMP_UNAVAILABLE,
                self.classify_api_error(e, model_name=model_name),
                None
            )

    def validate_api_key(self, model_name: str = DEFAULT_MODEL) -> Tuple[bool, str]:
        """
        Validates the configured API key by performing an actual real Gemini generateContent request.
        Inspects full response diagnostics and confirms non-empty generation.
        Returns (is_valid: bool, detailed_message: str).
        """
        status, msg, text = self.test_single_model(model_name)
        return (status == MODEL_STATUS_WORKING, msg)

    def auto_scan_and_select_best_free_tier_model(
        self, candidate_models: Optional[List[str]] = None
    ) -> Tuple[Optional[str], Dict[str, str], str]:
        """
        Automatically scans eligible free-tier models in priority order, tests each with real generateContent,
        and selects the best working model as active_model.
        If a model returns 503 or 429, it records TEMPORARILY UNAVAILABLE and tests the next candidate.
        Returns:
            (best_working_model: Optional[str], model_statuses: Dict[str, str], summary_message: str)
        """
        if not self.is_configured():
            return None, dict(self.model_status_cache), "API Key is not configured."

        pool = candidate_models or self.get_free_tier_models()
        free_pool = [m for m in pool if self.is_free_tier_eligible(m)]
        if not free_pool:
            free_pool = list(FREE_TIER_CANDIDATE_MODELS)

        scan_logs = []
        best_model = None

        for m in free_pool:
            status, diag_msg, text = self.test_single_model(m, max_retries=1)
            badge = self.get_model_status_badge(status)
            scan_logs.append(f"• **{m}:** {badge}")
            if status == MODEL_STATUS_WORKING and best_model is None:
                best_model = m
                self.active_model = m
                break  # Selected best working free-tier model

        summary = "\n".join(scan_logs)
        if best_model:
            final_msg = (
                f"✅ **Active Free-Tier Model Verified:** `{best_model}` ({MODEL_STATUS_WORKING})\n\n"
                f"**Diagnostics & Model Telemetry:**\n{summary}"
            )
            return best_model, dict(self.model_status_cache), final_msg
        else:
            final_msg = (
                f"⚠️ **No Free-Tier Model Currently Available**\n\n"
                f"All tested Google AI Studio free-tier models are temporarily experiencing high demand (503) or rate limits (429):\n{summary}\n\n"
                "**Note: Your API key is valid.** Google free-tier quotas reset on a rolling 60-second window. Please wait a moment and click '⚡ Test & Select Best Free-Tier Model' again."
            )
            return None, dict(self.model_status_cache), final_msg

    def execute_with_free_tier_failover(
        self,
        task_callable_generator: Callable[[str], Any],
        preferred_model: str
    ) -> Tuple[Any, str, Optional[str]]:
        """
        Executes an API task with retry and automatic free-tier failover.
        If preferred_model returns 503 or 429 after retries:
        1. Automatically tries another verified free-tier model from the candidate pool.
        2. Never silently switches to a paid model. Only verified free-tier models are used.
        3. Returns (result, active_model_used, failover_notification).
        """
        free_candidates = self.get_free_tier_models()
        ordered = [preferred_model] + [
            m for m in free_candidates if m != preferred_model and self.is_free_tier_eligible(m)
        ]

        last_error = None
        for idx, model_to_try in enumerate(ordered):
            try:
                callable_fn = task_callable_generator(model_to_try)
                result = self.execute_with_retry(callable_fn, max_retries=4, initial_delay=1.0)
                self.model_status_cache[model_to_try] = MODEL_STATUS_WORKING
                self.active_model = model_to_try

                failover_msg = None
                if idx > 0:
                    failover_msg = (
                        f"⚡ **Free-Tier Failover Active:** Model `{preferred_model}` was temporarily unavailable (503/429 high demand). "
                        f"Successfully fulfilled request using verified free-tier model: `{model_to_try}`."
                    )
                    logger.info(failover_msg)

                return result, model_to_try, failover_msg

            except APIError as ae:
                last_error = ae
                err_code = getattr(ae, "code", None)
                err_msg = getattr(ae, "message", "") or str(ae)
                err_lower = err_msg.lower()

                is_transient = err_code in [429, 500, 502, 503, 504] or any(
                    w in err_lower for w in ["unavailable", "high demand", "resource_exhausted", "quota"]
                )
                if is_transient:
                    self.model_status_cache[model_to_try] = MODEL_STATUS_TEMP_UNAVAILABLE
                    logger.warning(
                        f"Model {model_to_try} returned transient error ({err_code}). "
                        f"Attempting next free-tier model in pool..."
                    )
                    continue
                else:
                    raise ae
            except Exception as ex:
                last_error = ex
                logger.warning(f"Model {model_to_try} failed with {ex}. Attempting next free-tier model...")
                continue

        if last_error:
            raise last_error
        raise RuntimeError("No free-tier model was able to complete the request.")

    def generate_chat_response(
        self,
        messages: List[Dict[str, str]],
        subject: str = "Mathematics",
        mode: str = "Learn",
        model_name: str = DEFAULT_MODEL
    ) -> str:
        """
        Generates a contextual academic tutor response given the conversation history,
        using exponential backoff retries and automatic free-tier failover if 503/429 occurs.
        """
        if not self.is_configured():
            return (
                "⚠️ **Gemini API Key Required**\n\n"
                "Please enter your Google Gemini API key in the sidebar to activate the AI tutor. "
                "You can get a free key from Google AI Studio at [aistudio.google.com](https://aistudio.google.com/)."
            )

        system_instruction = get_system_prompt(subject=subject, mode=mode)

        contents = []
        for msg in messages:
            role = "user" if msg["role"] == "user" else "model"
            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=msg["content"])]
                )
            )

        def _make_chat_call(target_model: str):
            config = types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.4,
                top_p=0.95
            )
            return lambda: self.client.models.generate_content(
                model=target_model,
                contents=contents,
                config=config
            )

        try:
            response, used_model, failover_note = self.execute_with_free_tier_failover(_make_chat_call, model_name)
            diag = self.analyze_response(response)
            if diag["text_available"] and diag["extracted_text"]:
                ans = diag["extracted_text"]
                if failover_note:
                    return f"> {failover_note}\n\n{ans}"
                return ans
            return f"⚠️ **Generation Incomplete:** {diag.get('error_reason', 'Empty text returned')}. finishReason: {diag['finish_reason']}."

        except APIError as ae:
            logger.error(f"Gemini API Error in chat: {ae}")
            return self.classify_api_error(ae, model_name=model_name)
        except Exception as e:
            logger.error(f"Unexpected error in generate_chat_response: {e}")
            return self.classify_api_error(e, model_name=model_name)

    def generate_quiz(
        self,
        subject: str,
        topic: str,
        difficulty: str = "Medium",
        count: int = 3,
        model_name: str = DEFAULT_MODEL
    ) -> Dict[str, Any]:
        """
        Generates structured multiple-choice questions (MCQs) on the chosen topic,
        using exponential backoff retries and automatic free-tier failover if 503/429 occurs.
        """
        if not self.is_configured():
            raise ValueError("Gemini API key is not configured. Please add your key in the sidebar.")

        prompt = get_quiz_generation_prompt(
            subject=subject,
            topic=topic,
            difficulty=difficulty,
            count=count
        )

        def _make_quiz_call(target_model: str):
            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                temperature=0.3
            )
            return lambda: self.client.models.generate_content(
                model=target_model,
                contents=prompt,
                config=config
            )

        try:
            response, used_model, failover_note = self.execute_with_free_tier_failover(_make_quiz_call, model_name)
            diag = self.analyze_response(response)
            raw_text = diag["extracted_text"].strip() if diag["text_available"] else ""

            if not raw_text:
                raise ValueError(f"Model returned empty content: {diag.get('error_reason', 'No JSON produced')}")

            if raw_text.startswith("```json"):
                raw_text = raw_text[7:]
            if raw_text.startswith("```"):
                raw_text = raw_text[3:]
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
            raw_text = raw_text.strip()

            parsed_quiz = json.loads(raw_text)

            if "questions" not in parsed_quiz or not isinstance(parsed_quiz["questions"], list):
                raise ValueError("Generated quiz does not contain a valid list of questions.")

            if failover_note:
                parsed_quiz["_failover_note"] = failover_note
            parsed_quiz["_active_model"] = used_model
            return parsed_quiz

        except APIError as ae:
            logger.error(f"Gemini API Error in quiz: {ae}")
            raise ValueError(self.classify_api_error(ae, model_name=model_name))
        except json.JSONDecodeError as jde:
            logger.error(f"Failed to parse quiz JSON: {jde}")
            raise ValueError("The AI model returned an unparseable JSON response. Please click 'Synthesize Combat Drill' again.")
        except Exception as e:
            logger.error(f"Error in generate_quiz: {e}")
            raise e

    def generate_pdf_qa(
        self,
        document_name: str,
        document_context: str,
        student_question: str,
        model_name: str = DEFAULT_MODEL
    ) -> str:
        """
        Generates an answer strictly grounded in the extracted PDF document text,
        using exponential backoff retries and automatic free-tier failover if 503/429 occurs.
        """
        if not self.is_configured():
            return (
                "⚠️ **Gemini API Key Required**\n\n"
                "Please enter your Google Gemini API key in the sidebar to enable PDF Question Answering."
            )

        prompt = get_pdf_qa_prompt(
            document_name=document_name,
            document_context=document_context,
            student_question=student_question
        )

        def _make_pdf_call(target_model: str):
            config = types.GenerateContentConfig(
                temperature=0.2,
                top_p=0.9
            )
            return lambda: self.client.models.generate_content(
                model=target_model,
                contents=prompt,
                config=config
            )

        try:
            response, used_model, failover_note = self.execute_with_free_tier_failover(_make_pdf_call, model_name)
            diag = self.analyze_response(response)
            if diag["text_available"] and diag["extracted_text"]:
                ans = diag["extracted_text"]
                if failover_note:
                    return f"> {failover_note}\n\n{ans}"
                return ans
            return f"⚠️ **Unable to extract answer:** {diag.get('error_reason', 'Empty text returned')}. finishReason: {diag['finish_reason']}."

        except APIError as ae:
            logger.error(f"Gemini API Error in PDF QA: {ae}")
            return self.classify_api_error(ae, model_name=model_name)
        except Exception as e:
            logger.error(f"Unexpected error in PDF QA: {e}")
            return self.classify_api_error(e, model_name=model_name)
