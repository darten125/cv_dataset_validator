import csv
import json
from pathlib import Path

from app.interfaces.report_writer import ReportWriter
from domain.models.audit_result import AuditResult
from infrastructure.reporting.report_context_builder import ReportContextBuilder
from shared.exceptions import ReportWritingError
from shared.file_utils import ensure_directory

class CsvReportWriter(ReportWriter):
    def __init__(self, context_builder: ReportContextBuilder) -> None:
        self._context_builder = context_builder

    @property
    def format_name(self) -> str:
        return "csv"

    def write(self, result: AuditResult, output_dir: Path) -> Path:
        ensure_directory(output_dir)
        output_path = output_dir / "audit_findings.csv"
        findings = self._context_builder.build(result)["findings"]

        try:
            with output_path.open("w", newline="", encoding="utf-8") as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=[
                        "finding_type",
                        "severity",
                        "recommended_action",
                        "rule_name",
                        "item_id",
                        "split",
                        "image_path",
                        "label_path",
                        "message",
                        "details",
                    ],
                )
                writer.writeheader()
                for finding in findings:
                    row = dict(finding)
                    row["details"] = json.dumps(row["details"], ensure_ascii=False)
                    writer.writerow(row)
        except OSError as error:
            raise ReportWritingError(f"Unable to write CSV report: {error}") from error

        return output_path
