import json
from pathlib import Path

from evaluation.dataset import TEST_CASES
from evaluation.metrics import calculate_metrics

from providers.fake_llm import FakeLLMProvider
from providers.llm_client import LLMClient
from triage.pipeline import TriageAssistant
from providers.config import (
    PROVIDER_CONFIG,
    MAX_ATTEMPTS,
    FALLBACK_ATTEMPTS,
    INITIAL_BACKOFF,
    BACKOFF_MULTIPLIER
)

def create_client():
    primary_config = PROVIDER_CONFIG["orca-primary"]
    fallback_config = PROVIDER_CONFIG["orca-fallback"]

    primary = FakeLLMProvider(
        name="orca-primary",
        failure_rate=primary_config["failure_rate"],
        malformed_rate=primary_config["malformed_rate"],
        seed=primary_config["seed"]
    )

    fallback = FakeLLMProvider(
        name="orca-fallback",
        failure_rate=fallback_config["failure_rate"],
        malformed_rate=fallback_config["malformed_rate"],
        seed=fallback_config["seed"]
    )

    return LLMClient(
        primary=primary,
        fallback=fallback,
        max_attempts=MAX_ATTEMPTS,
        fallback_attempts=FALLBACK_ATTEMPTS,
        initial_backoff=0,
        backoff_multiplier=BACKOFF_MULTIPLIER
    )


def evaluate_prompt(prompt_version):
    client = create_client()
    assistant = TriageAssistant(client)

    results = []

    for case in TEST_CASES:
        previous_calls = len(client.call_history)

        prediction = assistant.triage(
            case_id=case["case_id"],
            case_note=case["note"],
            prompt_version=prompt_version
        )

        # Calculate the cost incurred for this individual case.
        new_calls = client.call_history[previous_calls:]

        case_cost = sum(
            record.cost for record in new_calls
        )

        results.append({
            "case_id": case["case_id"],
            "gold_tier": case["gold_tier"],
            "predicted_tier": prediction["urgency_tier"],
            "requires_human_review": prediction["requires_human_review"],
            "cost": case_cost
        })

    metrics = calculate_metrics(results)

    usage = client.get_usage_summary()

    return {
        "prompt_version": prompt_version,
        "metrics": metrics,
        "fallback_uses": usage["fallback_uses"],
        "results": results
    }


def main():
    v1_results = evaluate_prompt("v1")
    v2_results = evaluate_prompt("v2")

    report = {
        "v1": v1_results,
        "v2": v2_results
    }

    output_path = Path("outputs/evaluation_report.json")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== PROMPT COMPARISON ==========")

    for version, data in report.items():
        print(f"\n{version.upper()}")

        for metric, value in data["metrics"].items():
            print(f"{metric}: {value}")

        print("Fallback uses:", data["fallback_uses"])

    print("\nFull report saved to:", output_path)


if __name__ == "__main__":
    main()