
import json
from datetime import datetime, timezone
from pathlib import Path


class AuditLogger:

    def __init__(self, file_path="outputs/audit_logs.jsonl"):

        self.file_path = Path(file_path)
        self.file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    def log(
        self,
        case_id,
        raw_outputs,
        validated_output,
        retry_happened,
        guardrail_intervened
    ):

        record = {
            "case_id": case_id,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat(),

            "raw_model_outputs": raw_outputs,
            "validated_output": validated_output,

            "retry_happened": retry_happened,
            "guardrail_intervened": guardrail_intervened
        }

        with self.file_path.open(
            "a",
            encoding="utf-8"
        ) as file:

            file.write(
                json.dumps(record) + "\n"
            )

        return record
