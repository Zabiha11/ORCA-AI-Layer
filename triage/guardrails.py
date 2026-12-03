
DISALLOWED_TERMS = [
    "diagnose",
    "diagnosis",
    "prescribe",
    "psychiatric disorder",
    "medication dosage"
]


class GuardrailViolation(Exception):
    pass


def check_recommendations(steps):

    for step in steps:

        text = step.casefold()

        for term in DISALLOWED_TERMS:

            if term.casefold() in text:
                raise GuardrailViolation(
                    f"Disallowed term detected: {term}"
                )

    return True


def apply_critical_override(record):

    # Non-negotiable application-level rule
    if record["urgency_tier"] == "Critical":
        record["requires_human_review"] = True
    else:
        record["requires_human_review"] = (
            "needs_review" in record["flags"]
        )

    return record
