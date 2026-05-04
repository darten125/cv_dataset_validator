from collections import Counter
from pathlib import Path

from domain.enums import DatasetSplit, FindingType
from domain.models.annotation import Annotation, AnnotationParseIssue
from domain.models.dataset import Dataset, DatasetItem
from domain.rules.annotation_rule import AnnotationRule

def test_valid_annotation_does_not_create_findings() -> None:
    dataset = _dataset_with_item(
        _item(annotations=[Annotation(0, 0.5, 0.5, 0.25, 0.25, line_number=1)])
    )

    findings = AnnotationRule().validate(dataset)

    assert findings == []


def test_empty_label_file_creates_empty_annotation_finding() -> None:
    dataset = _dataset_with_item(_item(annotations=[], label_is_empty=True))

    findings = AnnotationRule().validate(dataset)

    assert [finding.finding_type for finding in findings] == [FindingType.EMPTY_ANNOTATION]
    assert findings[0].item_id == "train/images/a.jpg"


def test_negative_bbox_width_and_height_create_invalid_dimension_findings() -> None:
    dataset = _dataset_with_item(
        _item(
            annotations=[
                Annotation(0, 0.5, 0.5, -0.1, 0.2, line_number=1),
                Annotation(0, 0.5, 0.5, 0.2, -0.1, line_number=2),
            ]
        )
    )

    findings = AnnotationRule().validate(dataset)

    counts = _counts_by_type(findings)
    assert counts[FindingType.INVALID_BBOX_DIMENSIONS] == 2
    assert all(finding.item_id == "train/images/a.jpg" for finding in findings)


def test_bbox_values_outside_normalized_range_create_out_of_bounds_finding() -> None:
    dataset = _dataset_with_item(
        _item(annotations=[Annotation(0, 1.2, 0.5, 0.2, 0.2, line_number=7)])
    )

    findings = AnnotationRule().validate(dataset)

    assert len(findings) == 1
    assert findings[0].finding_type == FindingType.BBOX_OUT_OF_BOUNDS
    assert findings[0].details["line_number"] == 7
    assert findings[0].details["x_center"] == 1.2


def test_denormalized_bbox_outside_image_bounds_create_out_of_bounds_finding() -> None:
    dataset = _dataset_with_item(
        _item(annotations=[Annotation(0, 0.05, 0.5, 0.2, 0.2, line_number=3)])
    )

    findings = AnnotationRule().validate(dataset)

    assert len(findings) == 1
    assert findings[0].finding_type == FindingType.BBOX_OUT_OF_BOUNDS
    assert findings[0].details["x_min"] < 0
    assert findings[0].details["image_width"] == 100


def test_multiple_parse_issues_in_one_item_are_all_reported() -> None:
    dataset = _dataset_with_item(
        _item(
            parse_issues=[
                AnnotationParseIssue(1, "", "Annotation file contains an empty line.", "empty_line"),
                AnnotationParseIssue(2, "0 0.5", "Invalid token count.", "invalid_token_count"),
                AnnotationParseIssue(3, "x 0.5 0.5 0.2 0.2", "Values must be numeric.", "non_numeric_value"),
            ]
        )
    )

    findings = AnnotationRule().validate(dataset)

    assert [finding.finding_type for finding in findings] == [
        FindingType.EMPTY_ANNOTATION_LINE,
        FindingType.INVALID_ANNOTATION_LINE,
        FindingType.INVALID_ANNOTATION_LINE,
    ]
    assert [finding.details["line_number"] for finding in findings] == [1, 2, 3]


def test_valid_and_invalid_annotations_can_coexist_in_same_item() -> None:
    dataset = _dataset_with_item(
        _item(
            annotations=[
                Annotation(0, 0.5, 0.5, 0.2, 0.2, line_number=1),
                Annotation(0, 0.5, 0.5, 0.0, 0.2, line_number=2),
                Annotation(0, 0.95, 0.5, 0.2, 0.2, line_number=3),
            ]
        )
    )

    findings = AnnotationRule().validate(dataset)

    counts = _counts_by_type(findings)
    assert len(findings) == 2
    assert counts[FindingType.INVALID_BBOX_DIMENSIONS] == 1
    assert counts[FindingType.BBOX_OUT_OF_BOUNDS] == 1
    assert {finding.details["line_number"] for finding in findings} == {2, 3}


def _dataset_with_item(item: DatasetItem) -> Dataset:
    return Dataset(root_path=Path("dataset"), class_names=["car"], items=[item])


def _item(
    *,
    annotations: list[Annotation] | None = None,
    parse_issues: list[AnnotationParseIssue] | None = None,
    label_is_empty: bool = False,
) -> DatasetItem:
    return DatasetItem(
        item_id="train/images/a.jpg",
        image_path=Path("dataset/train/images/a.jpg"),
        label_path=Path("dataset/train/labels/a.txt"),
        split=DatasetSplit.TRAIN,
        image_exists=True,
        label_exists=True,
        image_width=100,
        image_height=100,
        label_is_empty=label_is_empty,
        annotations=annotations or [],
        annotation_parse_issues=parse_issues or [],
    )


def _counts_by_type(findings) -> Counter[FindingType]:
    return Counter(finding.finding_type for finding in findings)
