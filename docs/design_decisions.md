# ORCA AI Layer — Design Decisions Brief

## 1. System Overview

The ORCA AI Layer is a rule-constrained LLM triage assistant designed to classify incoming case notes into four urgency levels: Low, Medium, High, and Critical.

The system generates recommended next steps, identifies relevant flags, assigns a confidence score, and determines whether human review is required.

The design prioritizes reliability, safety, traceability, and controlled provider failures rather than relying entirely on an LLM's generated response.

## 2. LLM Integration and Provider Fallback

I implemented a provider abstraction layer to separate the triage application from the underlying LLM provider.

The system uses two simulated providers:

- **Primary:** orca-primary
- **Fallback:** orca-fallback

The primary provider is attempted up to three times when transient failures occur. Retries use exponential backoff, starting at 0.1 seconds and doubling after each failed attempt.

If all primary attempts fail, the system switches to the fallback provider, with one configured fallback attempt.

Provider usage, token consumption, and estimated cost are tracked by feature and provider.

The fallback provider is cheaper, but has a higher simulated malformed-response rate. Therefore, fallback responses are not automatically trusted. They go through the same validation and guardrail checks as primary responses.

If neither provider can return a usable response, the system activates a conservative fail-safe response that requires human review.

## 3. Structured Output Validation and Guardrails

LLM responses are treated as untrusted input.

The system validates the generated response against a structured schema containing:

- Urgency tier
- Recommended next steps
- Allowed flags
- Confidence score

Malformed JSON, missing fields, invalid urgency tiers, unsupported flags, and invalid confidence values are rejected.

The system allows two validation attempts. If the first response fails validation, it sends a corrective prompt describing the validation error and requests a corrected JSON response.

I also implemented a language guardrail that rejects recommendations containing restricted terms such as:

- diagnose
- diagnosis
- prescribe
- psychiatric disorder
- medication dosage

If the response still fails validation or violates the guardrail after the allowed retry, the system activates the fail-safe response.

**Critical urgency override:** A Critical classification always sets `requires_human_review` to `True` in application code. This decision is enforced independently of the LLM output.

Non-Critical cases can also require human review when the appropriate review flag is present.

## 4. Audit Logging

Every triage request is recorded in a JSON Lines audit file.

Each record includes:

- Case ID and UTC timestamp
- Raw model outputs and provider information
- Validated output
- Whether a corrective retry occurred
- Whether a guardrail intervention occurred

This provides traceability for debugging, reviewing model behavior, and investigating unexpected outputs.

## 5. Evaluation Strategy

I evaluated two prompt versions against the same ten labelled case notes.

The evaluation measures:

1. **Urgency agreement:** Percentage of predictions matching the supplied gold labels.
2. **Critical false-negative rate:** Percentage of gold Critical cases classified below Critical.
3. **Average token cost per case:** Estimated provider cost divided by the number of evaluated cases.
4. **Fallback usage:** Number of successful calls served by the fallback provider.

### Evaluation Results

| Metric | V1 | V2 |
|---|---:|---:|
| Urgency agreement | 50% | 50% |
| Critical false-negative rate | 0% | 0% |
| Average cost per case | $0.0006042 | $0.0006078 |
| Fallback uses | 0 | 0 |

Both prompts achieved the same agreement and Critical false-negative rate in this evaluation. V2 had a slightly higher estimated cost because its prompt was longer.

An important limitation is that the supplied fake provider uses predefined keyword rules rather than actual LLM reasoning. Consequently, this comparison tests the evaluation pipeline and token-cost differences, but does not establish that the prompts would perform equally with a real LLM.

## 6. Safety-First Evaluation and Regression Policy

I treat Critical false negatives as more serious than ordinary classification errors because missing an urgent safety concern could delay human intervention.

Therefore, overall urgency agreement should not be the only acceptance criterion.

For example, if a new prompt improves overall agreement by 4 percentage points but doubles the Critical false-negative rate, I would reject that prompt version.

The system should prioritize avoiding missed Critical cases, even if that means accepting some additional false-positive escalations.

My proposed prompt release criteria are:

- No increase in Critical false negatives.
- No unacceptable regression in overall urgency agreement.
- Cost remains within the configured budget.
- All schema validation, guardrail, and audit tests pass.

## 7. Limitations and Future Improvements

The current implementation uses simulated providers and a small ten-case evaluation dataset.

The keyword-based fake provider cannot represent the reasoning, uncertainty, or variability of a production LLM.

Further improvements would include:

- Testing with real LLM providers.
- Expanding the labelled evaluation dataset.
- Adding more adversarial and ambiguous test cases.
- Evaluating confidence calibration.
- Monitoring provider latency, failures, and cost.
- Adding human feedback to improve future evaluations.

## Conclusion

The ORCA AI Layer is designed around a safety-first approach. Provider fallback improves availability, structured validation and guardrails constrain generated responses, audit logs support traceability, and asymmetric evaluation ensures that Critical false negatives receive special attention.

The system is intended to support human caseworkers, not replace their judgment or make autonomous high-impact decisions.