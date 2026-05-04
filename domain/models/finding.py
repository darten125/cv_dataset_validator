from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from domain.enums import DatasetSplit, FindingType, RecommendedAction, Severity

@dataclass(slots=True)
class Finding:
    finding_type: FindingType
    severity: Severity
    recommended_action: RecommendedAction
    message: str
    rule_name: str
    item_id: str | None = None
    split: DatasetSplit | None = None
    image_path: Path | None = None
    label_path: Path | None = None
    details: dict[str, Any] = field(default_factory=dict)

    @property
    def is_dataset_level(self) -> bool:
        return self.item_id is None
