def calculate_metrics(results):
    total_cases = len(results)

    # Count predictions matching the expected urgency
    correct = sum(
        1 for result in results
        if result["predicted_tier"] == result["gold_tier"]
    )

    urgency_agreement = correct / total_cases if total_cases else 0

    # Critical false negatives:
    # Gold label is Critical, but model predicts something lower.
    critical_cases = [
        result for result in results
        if result["gold_tier"] == "Critical"
    ]

    critical_false_negatives = sum(
        1 for result in critical_cases
        if result["predicted_tier"] != "Critical"
    )

    critical_fn_rate = (
        critical_false_negatives / len(critical_cases)
        if critical_cases else 0
    )

    total_cost = sum(result["cost"] for result in results)

    average_cost = (
        total_cost / total_cases
        if total_cases else 0
    )

    return {
        "total_cases": total_cases,
        "correct_predictions": correct,
        "urgency_agreement": round(urgency_agreement * 100, 2),
        "critical_false_negatives": critical_false_negatives,
        "critical_cases": len(critical_cases),
        "critical_fn_rate": round(critical_fn_rate * 100, 2),
        "total_cost": round(total_cost, 8),
        "average_cost_per_case": round(average_cost, 8)
    }