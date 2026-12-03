# ORCA AI Layer — LLM Triage Assistant with Guardrails & Evaluation

## Overview

ORCA AI Layer is a Python-based LLM triage assistant that classifies incoming case notes into four urgency levels:

- Low
- Medium
- High
- Critical

It generates recommended next steps, identifies relevant flags, assigns a confidence score, and determines whether human review is required.

The system focuses on reliability, structured output, safety guardrails, provider fallback, cost tracking, and auditability.

## Key Features

- **LLM Provider Integration:** Supports primary and fallback simulated LLM providers.
- **Retry Mechanism:** Retries transient provider failures using exponential backoff.
- **Provider Fallback:** Switches to the fallback provider when primary attempts are exhausted.
- **Structured Output Validation:** Validates JSON responses against the expected schema.
- **Corrective Retry:** Requests a corrected response when validation fails.
- **Safety Guardrails:** Rejects recommendations containing restricted medical or diagnostic language.
- **Critical Override:** Forces human review whenever urgency is Critical.
- **Fail-safe Handling:** Returns a conservative human-review response when a usable model response cannot be obtained.
- **Audit Logging:** Records raw outputs, validated results, retries, guardrail interventions, and timestamps.
- **Usage and Cost Tracking:** Tracks input tokens, output tokens, estimated cost, and fallback usage.
- **Offline Evaluation:** Compares two prompt versions against ten labelled test cases.

## Project Structure

```text
ORCA-AI-Layer/
│
├── providers/
│   ├── fake_llm.py
│   ├── llm_client.py
│   └── config.py
│
├── triage/
│   ├── prompts.py
│   ├── validator.py
│   ├── guardrails.py
│   └── pipeline.py
│
├── evaluation/
│   ├── dataset.py
│   ├── metrics.py
│   └── run_evaluation.py
│
├── audit/
│   └── audit_logger.py
│
├── tests/
│   ├── test_client.py
│   ├── test_triage.py
│   └── test_fallback_cost.py
│
├── outputs/
│   ├── audit_logs.jsonl
│   └── evaluation_report.json
│
├── docs/
│   └── design_decisions.md
│
├── main.py
├── requirements.txt
└── README.md
```

## Technology Stack

- Python 3.11
- JSON
- Python standard library
- Pytest (for automated testing)

## Setup and Installation

### 1. Clone or download the project

Open the project folder in VS Code.

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

If pytest is not included:

```bash
pip install pytest
```

## Running the Application

From the project root:

```bash
python main.py
```

The application runs a sample triage request and displays the provider response and usage summary.

## Running Tests

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

The tests cover provider retries, fallback behavior, cost tracking, schema validation, guardrails, corrective retries, Critical overrides, and fail-safe handling.

## Running Offline Evaluation

Execute:

```bash
python -m evaluation.run_evaluation
```

The evaluation compares Prompt V1 and Prompt V2 using the labelled test dataset.

### Evaluation Metrics

- Urgency agreement
- Critical false-negative rate
- Average token cost per case
- Fallback provider usage

The generated evaluation report is saved to:

```text
outputs/evaluation_report.json
```

## Provider Configuration

Provider settings are maintained in `providers/config.py`.

| Configuration | Primary | Fallback |
|---|---:|---:|
| Provider | orca-primary | orca-fallback |
| Simulated failure rate | 15% | 2% |
| Simulated malformed rate | 5% | 25% |
| Input cost per million tokens | $3.00 | $0.50 |
| Output cost per million tokens | $15.00 | $1.50 |

The system uses three primary attempts and one fallback attempt by default.

## Audit Logging

Each triage request is recorded in:

```text
outputs/audit_logs.jsonl
```

The audit records include the case ID, timestamp, raw model outputs, validated output, retry status, and guardrail intervention status.

## Evaluation Results

The current offline evaluation produced:

| Metric | Prompt V1 | Prompt V2 |
|---|---:|---:|
| Urgency agreement | 50% | 50% |
| Critical false-negative rate | 0% | 0% |
| Average cost per case | $0.0006042 | $0.0006078 |
| Fallback uses | 0 | 0 |

These results are from simulated providers using predefined keyword-based classification rules. They validate the evaluation workflow and system integration, not the real-world performance of an LLM.

## Design Decisions

Detailed architectural choices, retry strategy, guardrail behavior, evaluation policy, limitations, and future improvements are documented in:

```text
docs/design_decisions.md
```

## Limitations

- Providers are simulated; no external LLM API is connected.
- The fake provider uses predefined keyword rules rather than actual language-model reasoning.
- Evaluation uses a small dataset of ten labelled cases.
- Token costs are estimates based on configured provider rates and simulated token counts.
- The system is intended to support human caseworkers, not replace human judgment.

## Future Improvements

- Integrate real LLM providers.
- Expand the labelled evaluation dataset.
- Add adversarial and ambiguous test cases.
- Improve confidence calibration and evaluation.
- Add latency and provider reliability monitoring.
- Introduce human feedback for continuous evaluation.

## License

Developed as part of the ORCA AI Layer engineering assignment.

