from collections import defaultdict

from domain.enums import FindingType, Severity
from domain.models.dataset import Dataset, DatasetItem
from domain.models.finding import Finding
from domain.rules.base_rule import BaseRule

class DuplicateRule(BaseRule):
    @property
    def rule_name(self) -> str:
        return "duplicate"

    def validate(self, dataset: Dataset) -> list[Finding]:
        findings: list[Finding] = []
        by_hash: dict[str, list[DatasetItem]] = defaultdict(list)

        for item in dataset.items:
            if item.image_hash:
                by_hash[item.image_hash].append(item)

        for image_hash, duplicates in by_hash.items():
            if len(duplicates) < 2:
                continue
            canonical = duplicates[0]
            for duplicate in duplicates[1:]:
                findings.append(
                    self._finding(
                        FindingType.DUPLICATE_ITEM,
                        Severity.WARNING,
                        "Image content exactly duplicates another dataset item.",
                        item_id=duplicate.item_id,
                        split=duplicate.split,
                        image_path=duplicate.image_path,
                        label_path=duplicate.label_path,
                        details={
                            "image_hash": image_hash,
                            "duplicate_of": canonical.item_id,
                        },
                    )
                )

        return findings
