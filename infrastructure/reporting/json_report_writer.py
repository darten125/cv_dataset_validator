import json
from pathlib import Path

from app.interfaces.report_writer import ReportWriter
from domain.models.audit_result import AuditResult
from infrastructure.reporting.report_context_builder import ReportContextBuilder
from shared.file_utils import ensure_directory
from shared.exceptions import ReportWritingError

class JsonReportWriter(ReportWriter):
    def __init__(self, context_builder: ReportContextBuilder) -> None:
        self._context_builder = context_builder

    @property
    def format_name(self) -> str:
        return "json"

    def write(self, result: AuditResult, output_dir: Path) -> Path:
        ensure_directory(output_dir)
        output_path = output_dir / "audit_report.json"
        try:
            output_path.write_text(
                json.dumps(self._context_builder.build(result), ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as error:
            raise ReportWritingError(f"Unable to write JSON report: {error}") from error
        return output_path
