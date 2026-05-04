from pathlib import Path
from typing import Any

from domain.enums import DatasetSplit, FindingType, Severity
from domain.models.audit_result import AuditResult
from domain.models.finding import Finding

class ReportContextBuilder:
    def build(self, result: AuditResult) -> dict[str, Any]:
        summary = result.dataset_summary
        return {
            "generated_at": result.generated_at,
            "summary": {
                "total_images": summary.total_images,
                "total_labels": summary.total_labels,
                "total_annotations": summary.total_annotations,
                "total_findings": result.total_findings,
                "has_critical_findings": result.has_critical_findings,
                "images_per_split": self._split_dict(summary.images_per_split),
                "labels_per_split": self._split_dict(summary.labels_per_split),
                "annotations_per_split": self._split_dict(summary.annotations_per_split),
                "class_distribution": {
                    str(class_id): count
                    for class_id, count in sorted(summary.class_distribution.items())
                },
                "class_names": summary.class_names,
            },
            "findings_by_severity": self._severity_dict(result.findings_by_severity),
            "findings_by_type": self._finding_type_dict(result.findings_by_type),
            "findings": [self._finding_to_dict(finding) for finding in result.findings],
        }

    def _finding_to_dict(self, finding: Finding) -> dict[str, Any]:
        return {
            "finding_type": finding.finding_type.value,
            "severity": finding.severity.value,
            "recommended_action": finding.recommended_action.value,
            "message": finding.message,
            "rule_name": finding.rule_name,
            "item_id": finding.item_id,
            "split": finding.split.value if finding.split else None,
            "image_path": self._path_to_string(finding.image_path),
            "label_path": self._path_to_string(finding.label_path),
            "details": self._make_json_safe(finding.details),
        }

    def _split_dict(self, data: dict[DatasetSplit, int]) -> dict[str, int]:
        return {split.value: data.get(split, 0) for split in DatasetSplit}

    def _severity_dict(self, data: dict[Severity, int]) -> dict[str, int]:
        return {severity.value: data.get(severity, 0) for severity in Severity}

    def _finding_type_dict(self, data: dict[FindingType, int]) -> dict[str, int]:
        return {finding_type.value: count for finding_type, count in data.items()}

    def _path_to_string(self, path: Path | None) -> str | None:
        return path.as_posix() if path is not None else None

    def _make_json_safe(self, value: Any) -> Any:
        if isinstance(value, Path):
            return value.as_posix()
        if hasattr(value, "value"):
            return value.value
        if isinstance(value, dict):
            return {str(key): self._make_json_safe(item) for key, item in value.items()}
        if isinstance(value, list):
            return [self._make_json_safe(item) for item in value]
        if isinstance(value, tuple):
            return [self._make_json_safe(item) for item in value]
        return value
