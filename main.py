
from providers.fake_llm import FakeLLMProvider
from providers.llm_client import LLMClient, LLMUnavailableError


# Primary provider
primary = FakeLLMProvider(
    name="orca-primary",
    failure_rate=0.15,
    malformed_rate=0.05,
    seed=42
)

# Fallback provider
fallback = FakeLLMProvider(
    name="orca-fallback",
    failure_rate=0.02,
    malformed_rate=0.25,
    seed=42
)


# Initialize integration client
client = LLMClient(
    primary=primary,
    fallback=fallback,
    max_attempts=3,
    fallback_attempts=1,
    initial_backoff=0.1,
    backoff_multiplier=2
)


# Example case
prompt = """
Classify the urgency of the humanitarian case.
Return a structured JSON response.
"""

case_note = """
Client reported their partner has access to a weapon
and recent threats were made.
"""


try:

    response = client.complete(
        prompt,
        case_note,
        feature="triage"
    )

    print("\nPROVIDER:", response.provider)
    print("RESPONSE:", response.text)
    print("INPUT TOKENS:", response.input_tokens)
    print("OUTPUT TOKENS:", response.output_tokens)

except LLMUnavailableError as error:

    print("SAFE FAILURE:", error)


# Display usage
print("\nUSAGE SUMMARY")

summary = client.get_usage_summary()

for key, value in summary.items():
    print(key, ":", value)
