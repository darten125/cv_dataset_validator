from abc import ABC, abstractmethod
from pathlib import Path

from domain.models.audit_result import AuditResult

class ReportWriter(ABC):
    @property
    @abstractmethod
    def format_name(self) -> str:
        pass

    @abstractmethod
    def write(self, result: AuditResult, output_dir: Path) -> Path:
        pass
