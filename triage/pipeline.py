
from providers.llm_client import LLMUnavailableError

from triage.prompts import (
    V1_PROMPT,
    V2_PROMPT,
    corrective_prompt
)

from triage.validator import validate_response, ValidationError
from triage.guardrails import (
    check_recommendations,
    apply_critical_override,
    GuardrailViolation
)

from audit.audit_logger import AuditLogger


class TriageAssistant:

    def __init__(self, llm_client, max_validation_attempts=2):

        self.llm_client = llm_client
        self.max_validation_attempts = max_validation_attempts

        self.audit = AuditLogger()

    def fail_safe(self, case_id):

        return {
            "case_id": case_id,
            "urgency_tier": "Critical",
            "recommended_next_steps": [
                "Do not take automated action.",
                "Escalate to a human caseworker for assessment."
            ],
            "flags": ["needs_review"],
            "confidence": 0.0,
            "requires_human_review": True
        }

    def triage(self, case_id, case_note, prompt_version="v1"):

        if prompt_version == "v1":
            prompt = V1_PROMPT

        elif prompt_version == "v2":
            prompt = V2_PROMPT

        else:
            raise ValueError("Unknown prompt version")

        raw_outputs = []
        retry_happened = False
        guardrail_intervened = False

        validated_output = None

        for attempt in range(self.max_validation_attempts):

            try:

                response = self.llm_client.complete(
                    prompt,
                    case_note,
                    feature="triage"
                )

                raw_outputs.append({
                    "provider": response.provider,
                    "text": response.text
                })

                # Validate model response
                validated_output = validate_response(
                    response.text
                )

                # Check disallowed language
                check_recommendations(
                    validated_output["recommended_next_steps"]
                )

                # Successful validation
                validated_output["case_id"] = case_id

                # Enforce application-level rules
                validated_output = apply_critical_override(
                    validated_output
                )

                break

            except (ValidationError, GuardrailViolation) as error:

                if isinstance(error, GuardrailViolation):
                    guardrail_intervened = True

                if attempt + 1 < self.max_validation_attempts:

                    retry_happened = True

                    prompt = corrective_prompt(
                        prompt,
                        str(error)
                    )

                else:
                    validated_output = None

            except LLMUnavailableError:

                # Both providers exhausted
                validated_output = None
                break

        # Fail-safe if validation never succeeded
        if validated_output is None:
            validated_output = self.fail_safe(case_id)

        # Audit every triage call
        self.audit.log(
            case_id=case_id,
            raw_outputs=raw_outputs,
            validated_output=validated_output,
            retry_happened=retry_happened,
            guardrail_intervened=guardrail_intervened
        )

        return validated_output
