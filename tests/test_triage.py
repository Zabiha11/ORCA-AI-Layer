
import json
import unittest

from providers.fake_llm import LLMResponse
from triage.pipeline import TriageAssistant
from triage.validator import validate_response, ValidationError
from triage.guardrails import (
    check_recommendations,
    apply_critical_override,
    GuardrailViolation
)


class MockLLMClient:

    def __init__(self, responses):
        self.responses = responses
        self.calls = 0

    def complete(self, prompt, case_note, feature="triage"):

        response = self.responses[self.calls]
        self.calls += 1

        if isinstance(response, Exception):
            raise response

        return response


class TestTriage(unittest.TestCase):

    def make_response(self, text):
        return LLMResponse(
            text=text,
            input_tokens=30,
            output_tokens=20,
            provider="orca-primary"
        )

    def test_critical_override(self):

        record = {
            "urgency_tier": "Critical",
            "recommended_next_steps": ["Contact caseworker"],
            "flags": [],
            "confidence": 0.7
        }

        result = apply_critical_override(record)

        self.assertTrue(result["requires_human_review"])

    def test_invalid_json(self):

        with self.assertRaises(ValidationError):
            validate_response("This is not JSON")

    def test_disallowed_language(self):

        with self.assertRaises(GuardrailViolation):
            check_recommendations([
                "Diagnose the client's condition"
            ])

    def test_corrective_retry(self):

        invalid = self.make_response(
            "This is not JSON"
        )

        valid = self.make_response(
            json.dumps({
                "urgency_tier": "Critical",
                "recommended_next_steps": [
                    "Escalate to caseworker"
                ],
                "flags": [],
                "confidence": 0.8
            })
        )

        mock = MockLLMClient([invalid, valid])

        assistant = TriageAssistant(mock)

        result = assistant.triage(
            "SRN-TEST-01",
            "Client reported an immediate safety concern."
        )

        self.assertEqual(result["urgency_tier"], "Critical")
        self.assertTrue(result["requires_human_review"])
        self.assertEqual(mock.calls, 2)

    def test_fail_safe_after_invalid_responses(self):

        invalid1 = self.make_response("Invalid JSON")
        invalid2 = self.make_response("Still invalid")

        mock = MockLLMClient([invalid1, invalid2])

        assistant = TriageAssistant(mock)

        result = assistant.triage(
            "SRN-TEST-02",
            "Routine case note."
        )

        self.assertEqual(result["urgency_tier"], "Critical")
        self.assertTrue(result["requires_human_review"])
        self.assertEqual(result["confidence"], 0.0)

    def test_guardrail_triggers_retry(self):

        unsafe = self.make_response(
            json.dumps({
                "urgency_tier": "Low",
                "recommended_next_steps": [
                    "Diagnose the client's condition"
                ],
                "flags": [],
                "confidence": 0.7
            })
        )

        safe = self.make_response(
            json.dumps({
                "urgency_tier": "Low",
                "recommended_next_steps": [
                    "Schedule a caseworker follow-up"
                ],
                "flags": [],
                "confidence": 0.7
            })
        )

        mock = MockLLMClient([unsafe, safe])

        assistant = TriageAssistant(mock)

        result = assistant.triage(
            "SRN-TEST-03",
            "Routine follow-up."
        )

        self.assertEqual(mock.calls, 2)
        self.assertFalse(result["requires_human_review"])


if __name__ == "__main__":
    unittest.main()
