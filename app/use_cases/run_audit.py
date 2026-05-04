from pathlib import Path

from app.dtos import AuditRunResponse
from app.interfaces.dataset_loader import DatasetLoader
from app.interfaces.report_writer import ReportWriter
from app.services.audit_service import AuditService
from domain.models.audit_result import AuditResult

class RunAuditUseCase:
    def __init__(
        self,
        dataset_loader: DatasetLoader,
        audit_service: AuditService,
        report_writers: list[ReportWriter] | None = None,
    ) -> None:
        self._dataset_loader = dataset_loader
        self._audit_service = audit_service
        self._report_writers = report_writers or []
        self.last_response = AuditRunResponse()

    def execute(
        self,
        dataset_path: Path,
        output_dir: Path | None = None,
    ) -> AuditResult:
        dataset = self._dataset_loader.load(dataset_path)
        result = self._audit_service.audit(dataset)

        report_paths: list[Path] = []
        if output_dir is not None:
            for writer in self._report_writers:
                report_paths.append(writer.write(result, output_dir))

        self.last_response = AuditRunResponse(report_paths=report_paths)
        return result
