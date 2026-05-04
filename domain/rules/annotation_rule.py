from domain.enums import FindingType, Severity
from domain.models.annotation import Annotation
from domain.models.dataset import Dataset, DatasetItem
from domain.models.finding import Finding
from domain.rules.base_rule import BaseRule

class AnnotationRule(BaseRule):
    @property
    def rule_name(self) -> str:
        return "annotation"

    def validate(self, dataset: Dataset) -> list[Finding]:
        findings: list[Finding] = []

        for item in dataset.items:
            if item.label_exists and not item.label_load_error:
                findings.extend(self._validate_label_content(item))

            for annotation in item.annotations:
                findings.extend(self._validate_annotation(item, annotation))

        return findings

    def _validate_label_content(self, item: DatasetItem) -> list[Finding]:
        findings: list[Finding] = []

        if item.label_is_empty and not item.annotations:
            findings.append(
                self._finding(
                    FindingType.EMPTY_ANNOTATION,
                    Severity.WARNING,
                    "Annotation file is empty.",
                    item_id=item.item_id,
                    split=item.split,
                    image_path=item.image_path,
                    label_path=item.label_path,
                )
            )

        for issue in item.annotation_parse_issues:
            finding_type = (
                FindingType.EMPTY_ANNOTATION_LINE
                if issue.reason == "empty_line"
                else FindingType.INVALID_ANNOTATION_LINE
            )
            severity = Severity.WARNING if issue.reason == "empty_line" else Severity.CRITICAL
            findings.append(
                self._finding(
                    finding_type,
                    severity,
                    issue.message,
                    item_id=item.item_id,
                    split=item.split,
                    image_path=item.image_path,
                    label_path=item.label_path,
                    details={
                        "line_number": issue.line_number,
                        "raw_line": issue.raw_line,
                        "reason": issue.reason,
                    },
                )
            )

        return findings

    def _validate_annotation(
        self,
        item: DatasetItem,
        annotation: Annotation,
    ) -> list[Finding]:
        findings: list[Finding] = []

        if annotation.width <= 0 or annotation.height <= 0:
            findings.append(
                self._finding(
                    FindingType.INVALID_BBOX_DIMENSIONS,
                    Severity.CRITICAL,
                    "Bounding box width and height must be positive.",
                    item_id=item.item_id,
                    split=item.split,
                    image_path=item.image_path,
                    label_path=item.label_path,
                    details=self._annotation_details(annotation),
                )
            )

        has_positive_dimensions = annotation.width > 0 and annotation.height > 0
        normalized_values = (
            annotation.x_center,
            annotation.y_center,
            annotation.width,
            annotation.height,
        )
        normalized_values_in_range = all(0 <= value <= 1 for value in normalized_values)
        if not normalized_values_in_range:
            findings.append(
                self._finding(
                    FindingType.BBOX_OUT_OF_BOUNDS,
                    Severity.CRITICAL,
                    "YOLO-normalized bbox values must be in the [0, 1] range.",
                    item_id=item.item_id,
                    split=item.split,
                    image_path=item.image_path,
                    label_path=item.label_path,
                    details=self._annotation_details(annotation),
                )
            )

        if item.image_width and item.image_height and has_positive_dimensions and normalized_values_in_range:
            x_min = (annotation.x_center - annotation.width / 2) * item.image_width
            y_min = (annotation.y_center - annotation.height / 2) * item.image_height
            x_max = (annotation.x_center + annotation.width / 2) * item.image_width
            y_max = (annotation.y_center + annotation.height / 2) * item.image_height

            if x_min < 0 or y_min < 0 or x_max > item.image_width or y_max > item.image_height:
                details = self._annotation_details(annotation)
                details.update(
                    {
                        "x_min": x_min,
                        "y_min": y_min,
                        "x_max": x_max,
                        "y_max": y_max,
                        "image_width": item.image_width,
                        "image_height": item.image_height,
                    }
                )
                findings.append(
                    self._finding(
                        FindingType.BBOX_OUT_OF_BOUNDS,
                        Severity.CRITICAL,
                        "Denormalized bbox extends outside image bounds.",
                        item_id=item.item_id,
                        split=item.split,
                        image_path=item.image_path,
                        label_path=item.label_path,
                        details=details,
                    )
                )

        return findings

    def _annotation_details(self, annotation: Annotation) -> dict[str, int | float | str]:
        return {
            "class_id": annotation.class_id,
            "x_center": annotation.x_center,
            "y_center": annotation.y_center,
            "width": annotation.width,
            "height": annotation.height,
            "line_number": annotation.line_number,
            "raw_line": annotation.raw_line,
        }
