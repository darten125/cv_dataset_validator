from collections import Counter

from domain.constants import REQUIRED_SPLITS
from domain.enums import DatasetSplit, FindingType, Severity
from domain.models.dataset import Dataset
from domain.models.finding import Finding
from domain.rules.base_rule import BaseRule

class SplitRule(BaseRule):
    @property
    def rule_name(self) -> str:
        return "split"

    def validate(self, dataset: Dataset) -> list[Finding]:
        findings: list[Finding] = []
        split_counts = Counter(item.split for item in dataset.items)

        for required_split in REQUIRED_SPLITS:
            if split_counts.get(required_split, 0) == 0:
                findings.append(
                    self._finding(
                        FindingType.SPLIT_INCONSISTENCY,
                        Severity.WARNING,
                        f"Required split '{required_split.value}' has no images.",
                        details={"split": required_split.value},
                    )
                )

        valid_splits = set(DatasetSplit)
        for item in dataset.items:
            if item.split not in valid_splits:
                findings.append(
                    self._finding(
                        FindingType.SPLIT_INCONSISTENCY,
                        Severity.CRITICAL,
                        "Dataset item has an unsupported split assignment.",
                        item_id=item.item_id,
                        split=item.split,
                        image_path=item.image_path,
                        label_path=item.label_path,
                        details={"split": str(item.split)},
                    )
                )

        return findings
