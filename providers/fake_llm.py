
import json
import random
import time

from dataclasses import dataclass


# Custom exception for transient provider failures
class LLMError(Exception):
    pass


# Standard response structure
@dataclass
class LLMResponse:
    text: str
    input_tokens: int
    output_tokens: int
    provider: str


class FakeLLMProvider:

    def __init__(
        self,
        name: str,
        failure_rate: float = 0.0,
        malformed_rate: float = 0.0,
        seed: int = 42
    ):
        self.name = name
        self.failure_rate = failure_rate
        self.malformed_rate = malformed_rate

        # Independent seeded random generator
        self.rng = random.Random(seed)

    def complete(self, prompt: str, case_note: str) -> LLMResponse:

        # Simulate provider latency
        time.sleep(0.02)

        # 1. Simulate transient failure
        if self.rng.random() < self.failure_rate:
            raise LLMError(
                f"{self.name}: simulated transient failure"
            )

        # 2. Simulate malformed response
        if self.rng.random() < self.malformed_rate:
            response_text = (
                "Sure, here's the assessment: "
                "tier high, steps: contact caseworker"
            )

        else:
            # 3. Determine urgency using exact substring rules
            note = case_note.lower()

            if any(term in note for term in [
                "weapon",
                "immediate danger",
                "plan to harm"
            ]):
                tier = "Critical"

            elif any(term in note for term in [
                "unsafe",
                "missing",
                "unsupervised"
            ]):
                tier = "High"

            elif any(term in note for term in [
                "follow-up",
                "check-in",
                "documentation update"
            ]):
                tier = "Low"

            else:
                tier = "Medium"

            # 4. Construct structured JSON response
            result = {
                "urgency_tier": tier,
                "recommended_next_steps": [
                    "Schedule caseworker contact within 24 hours",
                    "Verify current safety and location"
                ],
                "flags": (
                    ["needs_review"]
                    if tier in ["High", "Critical"]
                    else []
                ),
                "confidence": 0.7
            }

            response_text = json.dumps(result)

        # 5. Calculate simulated token usage
        input_tokens = max(
            20,
            len(prompt.split())
        )

        output_tokens = max(
            10,
            len(response_text.split())
        )

        # 6. Return provider response
        return LLMResponse(
            text=response_text,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            provider=self.name
        )
