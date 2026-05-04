from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from domain.enums import DatasetSplit, FindingType, Severity
from domain.models.dataset import Dataset
from domain.models.finding import Finding
from domain.policies.action_policy import ActionPolicy

class BaseRule(ABC):
    def __init__(self, action_policy: ActionPolicy | None = None) -> None:
        self._action_policy = action_policy or ActionPolicy()

    @property
    @abstractmethod
    def rule_name(self) -> str:
        pass

    @abstractmethod
    def validate(self, dataset: Dataset) -> list[Finding]:
        pass

    def _finding(
        self,
        finding_type: FindingType,
        severity: Severity,
        message: str,
        *,
        item_id: str | None = None,
        split: DatasetSplit | None = None,
        image_path: Path | None = None,
        label_path: Path | None = None,
        details: dict[str, Any] | None = None,
    ) -> Finding:
        return Finding(
            finding_type=finding_type,
            severity=severity,
            recommended_action=self._action_policy.recommend(finding_type, severity),
            message=message,
            rule_name=self.rule_name,
            item_id=item_id,
            split=split,
            image_path=image_path,
            label_path=label_path,
            details=details or {},
        )
