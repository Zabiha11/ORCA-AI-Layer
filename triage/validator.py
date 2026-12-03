
import json


ALLOWED_TIERS = {
    "Low",
    "Medium",
    "High",
    "Critical"
}

ALLOWED_FLAGS = {
    "needs_review",
    "safety_concern",
    "unconfirmed_report"
}


class ValidationError(Exception):
    pass


def validate_response(raw_text):

    # Step 1: Parse JSON
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError:
        raise ValidationError("Malformed JSON")

    # Step 2: Ensure JSON is an object
    if not isinstance(data, dict):
        raise ValidationError("Response must be a JSON object")

    # Step 3: Check required fields
    required_fields = {
        "urgency_tier",
        "recommended_next_steps",
        "flags",
        "confidence"
    }

    missing = required_fields - data.keys()

    if missing:
        raise ValidationError(
            f"Missing fields: {sorted(missing)}"
        )

    # Step 4: Validate urgency
    if data["urgency_tier"] not in ALLOWED_TIERS:
        raise ValidationError("Invalid urgency tier")

    # Step 5: Validate recommended steps
    steps = data["recommended_next_steps"]

    if not isinstance(steps, list) or not steps:
        raise ValidationError(
            "Recommended steps must be a non-empty list"
        )

    if not all(
        isinstance(step, str) and step.strip()
        for step in steps
    ):
        raise ValidationError(
            "Every recommended step must be a non-empty string"
        )

    # Step 6: Validate flags
    flags = data["flags"]

    if not isinstance(flags, list):
        raise ValidationError("Flags must be a list")

    if not all(
        isinstance(flag, str) and flag in ALLOWED_FLAGS
        for flag in flags
    ):
        raise ValidationError("Unknown flag detected")

    # Step 7: Validate confidence
    confidence = data["confidence"]

    if (
        isinstance(confidence, bool)
        or not isinstance(confidence, (int, float))
        or not 0 <= confidence <= 1
    ):
        raise ValidationError(
            "Confidence must be between 0 and 1"
        )

    return {
        "urgency_tier": data["urgency_tier"],
        "recommended_next_steps": steps,
        "flags": list(dict.fromkeys(flags)),
        "confidence": float(confidence)
    }
