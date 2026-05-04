from dataclasses import dataclass, field

from domain.enums import FindingType, Severity
from domain.models.dataset_summary import DatasetSummary
from domain.models.finding import Finding

@dataclass(slots=True)
class AuditResult:
    findings: list[Finding] = field(default_factory=list)
    dataset_summary: DatasetSummary = field(default_factory=DatasetSummary)
    findings_by_severity: dict[Severity, int] = field(default_factory=dict)
    findings_by_type: dict[FindingType, int] = field(default_factory=dict)
    summary: dict[str, int] = field(default_factory=dict)
    generated_at: str | None = None

    @property
    def total_findings(self) -> int:
        return len(self.findings)

    @property
    def has_critical_findings(self) -> bool:
        return self.findings_by_severity.get(Severity.CRITICAL, 0) > 0
