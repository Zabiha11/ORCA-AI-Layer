from providers.config import PROVIDER_CONFIG
import time

from collections import defaultdict
from dataclasses import dataclass, field

from providers.fake_llm import FakeLLMProvider, LLMError


# Raised when both providers are exhausted
class LLMUnavailableError(Exception):
    pass

@dataclass
class UsageRecord:
    feature: str
    provider: str
    input_tokens: int
    output_tokens: int
    attempts: int
    fallback_used: bool

    @property
    def total_tokens(self):
        return self.input_tokens + self.output_tokens

    @property
    def cost(self):
        rates = PROVIDER_CONFIG[self.provider]

        return (
            self.input_tokens * rates["input_cost"] / 1_000_000
            + self.output_tokens * rates["output_cost"] / 1_000_000
        )


@dataclass
class FeatureUsage:
    calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    total_cost: float = 0.0
    fallback_calls: int = 0


class LLMClient:

    def __init__(
        self,
        primary,
        fallback,
        max_attempts=3,
        fallback_attempts=1,
        initial_backoff=0.1,
        backoff_multiplier=2
    ):

        self.primary = primary
        self.fallback = fallback

        self.max_attempts = max_attempts
        self.fallback_attempts = fallback_attempts

        self.initial_backoff = initial_backoff
        self.backoff_multiplier = backoff_multiplier

        # Individual call records
        self.call_history = []

        # Cumulative usage by feature
        self.usage_by_feature = defaultdict(FeatureUsage)

        # Cumulative usage by provider
        self.usage_by_provider = defaultdict(FeatureUsage)

        self.total_attempts = 0
        self.fallback_uses = 0

    def complete(self, prompt, case_note, feature="triage"):

        attempts = 0

        # Try primary provider
        for attempt in range(1, self.max_attempts + 1):

            attempts += 1
            self.total_attempts += 1

            try:
                response = self.primary.complete(
                    prompt,
                    case_note
                )

                self._record_usage(
                    response,
                    feature,
                    attempts,
                    fallback_used=False
                )

                return response

            except LLMError:
                if attempt < self.max_attempts:
                    delay = (
                        self.initial_backoff
                        * self.backoff_multiplier ** (attempt - 1)
                    )

                    time.sleep(delay)

        # Primary exhausted: switch to fallback
        for _ in range(self.fallback_attempts):

            attempts += 1
            self.total_attempts += 1

            try:
                response = self.fallback.complete(
                    prompt,
                    case_note
                )

                self.fallback_uses += 1

                self._record_usage(
                    response,
                    feature,
                    attempts,
                    fallback_used=True
                )

                return response

            except LLMError:
                continue

        # Both providers exhausted
        raise LLMUnavailableError(
            "Primary and fallback providers are unavailable."
        )

    def _record_usage(
        self,
        response,
        feature,
        attempts,
        fallback_used
    ):

        record = UsageRecord(
            feature=feature,
            provider=response.provider,
            input_tokens=response.input_tokens,
            output_tokens=response.output_tokens,
            attempts=attempts,
            fallback_used=fallback_used
        )

        self.call_history.append(record)

        for usage in [
            self.usage_by_feature[feature],
            self.usage_by_provider[response.provider]
        ]:

            usage.calls += 1
            usage.input_tokens += response.input_tokens
            usage.output_tokens += response.output_tokens
            usage.total_cost += record.cost

            if fallback_used:
                usage.fallback_calls += 1

    def get_usage_summary(self):

        return {
            "total_attempts": self.total_attempts,
            "successful_calls": len(self.call_history),
            "fallback_uses": self.fallback_uses,

            "features": {
                name: vars(usage)
                for name, usage in self.usage_by_feature.items()
            },

            "providers": {
                name: vars(usage)
                for name, usage in self.usage_by_provider.items()
            },

            "total_cost": sum(
                record.cost for record in self.call_history
            )
        }
