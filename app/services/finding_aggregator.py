from collections import Counter

from domain.enums import DatasetSplit, FindingType, Severity
from domain.models.audit_result import AuditResult
from domain.models.dataset import Dataset
from domain.models.dataset_summary import DatasetSummary
from domain.models.finding import Finding
from shared.time_utils import utc_now_iso

class FindingAggregator:
    def aggregate(self, dataset: Dataset, findings: list[Finding]) -> AuditResult:
        dataset_summary = self._build_dataset_summary(dataset)
        severity_counts = Counter(finding.severity for finding in findings)
        type_counts = Counter(finding.finding_type for finding in findings)

        return AuditResult(
            findings=findings,
            dataset_summary=dataset_summary,
            findings_by_severity={severity: severity_counts.get(severity, 0) for severity in Severity},
            findings_by_type={
                finding_type: type_counts.get(finding_type, 0)
                for finding_type in FindingType
                if type_counts.get(finding_type, 0) > 0
            },
            summary={
                "total_findings": len(findings),
                "dataset_level_findings": sum(1 for finding in findings if finding.is_dataset_level),
                "item_level_findings": sum(1 for finding in findings if not finding.is_dataset_level),
            },
            generated_at=utc_now_iso(),
        )

    def _build_dataset_summary(self, dataset: Dataset) -> DatasetSummary:
        images_per_split: dict[DatasetSplit, int] = {split: 0 for split in DatasetSplit}
        labels_per_split: dict[DatasetSplit, int] = {split: 0 for split in DatasetSplit}
        annotations_per_split: dict[DatasetSplit, int] = {split: 0 for split in DatasetSplit}
        class_distribution: dict[int, int] = {}

        for item in dataset.items:
            if item.image_exists:
                images_per_split[item.split] = images_per_split.get(item.split, 0) + 1
            if item.label_exists:
                labels_per_split[item.split] = labels_per_split.get(item.split, 0) + 1

            annotations_per_split[item.split] = (
                annotations_per_split.get(item.split, 0) + len(item.annotations)
            )

            for annotation in item.annotations:
                class_distribution[annotation.class_id] = (
                    class_distribution.get(annotation.class_id, 0) + 1
                )

        return DatasetSummary(
            total_images=sum(images_per_split.values()),
            total_labels=sum(labels_per_split.values()),
            total_annotations=sum(annotations_per_split.values()),
            images_per_split=images_per_split,
            labels_per_split=labels_per_split,
            annotations_per_split=annotations_per_split,
            class_distribution=class_distribution,
            class_names=list(dataset.class_names),
        )
