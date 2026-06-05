import re
from typing import Tuple
import sys, os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config.settings import (
    MAX_INPUT_LENGTH,
    BLOCKED_KEYWORDS,
    ALLOWED_TOPICS,
)
 
 
class InputGuardrail:
    """Validates and sanitizes user inputs before they reach the LLM."""
 
    def validate(self, user_input: str) -> Tuple[bool, str]:
        """
        Returns (is_valid: bool, message: str).
        If invalid, message explains why.
        """
        # 1. Empty check
        if not user_input or not user_input.strip():
            return False, "⚠️ Input cannot be empty. Please ask a cloud cost question."
 
        # 2. Length check
        if len(user_input) > MAX_INPUT_LENGTH:
            return False, (
                f"⚠️ Input too long ({len(user_input)} chars). "
                f"Please keep your question under {MAX_INPUT_LENGTH} characters."
            )
 
        # 3. Prompt injection / jailbreak detection
        lowered = user_input.lower()
        for kw in BLOCKED_KEYWORDS:
            if kw in lowered:
                return False, (
                    f"🚫 Your input contains a restricted phrase: **'{kw}'**. "
                    "This agent only handles cloud cost optimization queries."
                )
 
        # 4. Topic relevance check (soft – at least one cloud keyword expected)
        has_relevant_topic = any(topic in lowered for topic in ALLOWED_TOPICS)
        # Allow generic greetings / help requests
        generic_ok = any(w in lowered for w in ["hello", "hi", "help", "what can you", "how do you", "who are you"])
        if not has_relevant_topic and not generic_ok:
            return False, (
                "🌐 This agent specialises in **cloud cost optimization**. "
                "Please ask something related to AWS/Azure/GCP costs, billing, "
                "rightsizing, reserved instances, storage, or waste reduction."
            )
 
        return True, "OK"
 
    def sanitize(self, user_input: str) -> str:
        """Strip leading/trailing whitespace and collapse internal spaces."""
        sanitized = user_input.strip()
        sanitized = re.sub(r"\s+", " ", sanitized)
        return sanitized
 
 
class OutputGuardrail:
    """Validates agent outputs before displaying them to the user."""
 
    # Patterns that should never appear in a financial/cloud response
    SENSITIVE_PATTERNS = [
        r"\b[A-Z0-9]{20}\b",          # Looks like an AWS Access Key
        r"AKIA[0-9A-Z]{16}",           # AWS Access Key ID pattern
        r"(?i)password\s*[:=]\s*\S+",  # password: <value>
        r"(?i)secret\s*[:=]\s*\S+",    # secret: <value>
    ]
 
    def validate(self, output: str) -> Tuple[bool, str]:
        """Check for sensitive data leakage in the LLM response."""
        for pattern in self.SENSITIVE_PATTERNS:
            if re.search(pattern, output):
                return False, (
                    "⚠️ The response was blocked because it appeared to contain "
                    "sensitive credentials or secrets. Please rephrase your query."
                )
        return True, "OK"
 
    def format_response(self, output: str) -> str:
        """Ensure response is clean and well-formatted."""
        # Remove any accidental leading/trailing whitespace
        return output.strip()