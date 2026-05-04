from domain.constants import CLASS_IMBALANCE_WARNING_RATIO, MIN_OBJECTS_FOR_STATISTICS_WARNING
from domain.enums import DatasetSplit, FindingType, Severity
from domain.models.dataset import Dataset
from domain.models.finding import Finding
from domain.rules.base_rule import BaseRule

class StatisticsRule(BaseRule):
    @property
    def rule_name(self) -> str:
        return "statistics"

    def validate(self, dataset: Dataset) -> list[Finding]:
        findings: list[Finding] = []
        total_images = sum(1 for item in dataset.items if item.image_exists)
        total_annotations = sum(len(item.annotations) for item in dataset.items)

        if total_images == 0:
            findings.append(
                self._finding(
                    FindingType.DATASET_STATISTICS_WARNING,
                    Severity.CRITICAL,
                    "Dataset contains no readable image entries.",
                    details={"total_images": total_images},
                )
            )

        if total_annotations < MIN_OBJECTS_FOR_STATISTICS_WARNING:
            findings.append(
                self._finding(
                    FindingType.DATASET_STATISTICS_WARNING,
                    Severity.WARNING,
                    "Dataset contains no parsed object annotations.",
                    details={"total_annotations": total_annotations},
                )
            )

        class_distribution = self._class_distribution(dataset)
        unused_classes = [
            index
            for index in range(len(dataset.class_names))
            if class_distribution.get(index, 0) == 0
        ]
        if unused_classes:
            findings.append(
                self._finding(
                    FindingType.DATASET_STATISTICS_WARNING,
                    Severity.WARNING,
                    "Some classes declared in data.yaml are not used by parsed annotations.",
                    details={"unused_class_ids": unused_classes},
                )
            )

        positive_counts = [count for count in class_distribution.values() if count > 0]
        if len(positive_counts) > 1:
            min_count = min(positive_counts)
            max_count = max(positive_counts)
            if min_count > 0 and max_count / min_count >= CLASS_IMBALANCE_WARNING_RATIO:
                findings.append(
                    self._finding(
                        FindingType.DATASET_STATISTICS_WARNING,
                        Severity.WARNING,
                        "Class distribution is strongly imbalanced.",
                        details={
                            "min_class_count": min_count,
                            "max_class_count": max_count,
                            "ratio": max_count / min_count,
                        },
                    )
                )

        for split in DatasetSplit:
            if not any(item.split == split for item in dataset.items) and split != DatasetSplit.TEST:
                findings.append(
                    self._finding(
                        FindingType.DATASET_STATISTICS_WARNING,
                        Severity.WARNING,
                        f"Split '{split.value}' is empty.",
                        details={"split": split.value},
                    )
                )

        return findings

    def _class_distribution(self, dataset: Dataset) -> dict[int, int]:
        distribution: dict[int, int] = {}
        for item in dataset.items:
            for annotation in item.annotations:
                distribution[annotation.class_id] = distribution.get(annotation.class_id, 0) + 1
        return distribution
