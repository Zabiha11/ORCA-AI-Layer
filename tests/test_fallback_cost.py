from providers.fake_llm import FakeLLMProvider
from providers.llm_client import LLMClient


primary = FakeLLMProvider(
    name="orca-primary",
    failure_rate=1.0,
    malformed_rate=0.0,
    seed=42
)

fallback = FakeLLMProvider(
    name="orca-fallback",
    failure_rate=0.0,
    malformed_rate=0.0,
    seed=42
)

client = LLMClient(
    primary=primary,
    fallback=fallback,
    max_attempts=3,
    fallback_attempts=1,
    initial_backoff=0
)

response = client.complete(
    prompt="Classify this case.",
    case_note="Routine follow-up completed.",
    feature="triage"
)

print("Provider used:", response.provider)
print("Usage summary:")
print(client.get_usage_summary())

assert response.provider == "orca-fallback"
assert client.fallback_uses == 1
assert client.call_history[0].cost > 0

print("\nFallback and cost tracking test passed.")