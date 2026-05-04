from domain.models.audit_result import AuditResult
from domain.models.dataset import Dataset
from domain.models.finding import Finding

from app.services.finding_aggregator import FindingAggregator
from app.services.rule_registry import RuleRegistry

class AuditService:
    def __init__(
        self,
        rule_registry: RuleRegistry,
        finding_aggregator: FindingAggregator,
    ) -> None:
        self._rule_registry = rule_registry
        self._finding_aggregator = finding_aggregator

    def audit(self, dataset: Dataset) -> AuditResult:
        findings: list[Finding] = []

        for rule in self._rule_registry.active_rules():
            findings.extend(rule.validate(dataset))

        return self._finding_aggregator.aggregate(dataset, findings)
