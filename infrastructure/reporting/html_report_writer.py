from html import escape
from pathlib import Path

from app.interfaces.report_writer import ReportWriter
from domain.models.audit_result import AuditResult
from infrastructure.reporting.report_context_builder import ReportContextBuilder
from shared.exceptions import ReportWritingError
from shared.file_utils import ensure_directory

class HtmlReportWriter(ReportWriter):
    def __init__(
        self,
        context_builder: ReportContextBuilder,
        template_path: Path = Path("templates/report.html.jinja"),
    ) -> None:
        self._context_builder = context_builder
        self._template_path = template_path

    @property
    def format_name(self) -> str:
        return "html"

    def write(self, result: AuditResult, output_dir: Path) -> Path:
        ensure_directory(output_dir)
        output_path = output_dir / "audit_report.html"
        context = self._context_builder.build(result)

        try:
            template = self._template_path.read_text(encoding="utf-8")
            output_path.write_text(self._render(template, context), encoding="utf-8")
        except OSError as error:
            raise ReportWritingError(f"Unable to write HTML report: {error}") from error

        return output_path

    def _render(self, template: str, context: dict) -> str:
        summary = context["summary"]
        rows = []
        for finding in context["findings"]:
            rows.append(
                "<tr>"
                f"<td>{escape(finding['severity'] or '')}</td>"
                f"<td>{escape(finding['finding_type'] or '')}</td>"
                f"<td>{escape(finding['rule_name'] or '')}</td>"
                f"<td>{escape(finding['item_id'] or '')}</td>"
                f"<td>{escape(finding['message'] or '')}</td>"
                f"<td>{escape(finding['recommended_action'] or '')}</td>"
                "</tr>"
            )

        replacements = {
            "{{ generated_at }}": escape(str(context.get("generated_at") or "")),
            "{{ total_images }}": str(summary["total_images"]),
            "{{ total_labels }}": str(summary["total_labels"]),
            "{{ total_annotations }}": str(summary["total_annotations"]),
            "{{ total_findings }}": str(summary["total_findings"]),
            "{{ findings_rows }}": "\n".join(rows),
        }

        rendered = template
        for placeholder, value in replacements.items():
            rendered = rendered.replace(placeholder, value)
        return rendered
