from pathlib import Path

from domain.enums import DatasetSplit, FindingType
from domain.models.annotation import Annotation
from domain.models.dataset import Dataset, DatasetItem
from domain.rules.class_rule import ClassRule

def test_valid_class_ids_do_not_create_findings() -> None:
    dataset = _dataset_with_annotations(
        [
            Annotation(0, 0.5, 0.5, 0.2, 0.2, line_number=1),
            Annotation(1, 0.5, 0.5, 0.2, 0.2, line_number=2),
        ],
        class_names=["car", "bus"],
    )

    findings = ClassRule().validate(dataset)

    assert findings == []


def test_negative_class_id_creates_invalid_class_finding() -> None:
    dataset = _dataset_with_annotations(
        [Annotation(-1, 0.5, 0.5, 0.2, 0.2, line_number=4)],
        class_names=["car"],
    )

    findings = ClassRule().validate(dataset)

    assert len(findings) == 1
    assert findings[0].finding_type == FindingType.INVALID_CLASS_ID
    assert findings[0].details["class_id"] == -1
    assert findings[0].details["line_number"] == 4


def test_mixed_valid_and_invalid_class_ids_report_only_invalid_annotations() -> None:
    dataset = _dataset_with_annotations(
        [
            Annotation(0, 0.5, 0.5, 0.2, 0.2, line_number=1),
            Annotation(2, 0.5, 0.5, 0.2, 0.2, line_number=2),
            Annotation(1, 0.5, 0.5, 0.2, 0.2, line_number=3),
            Annotation(99, 0.5, 0.5, 0.2, 0.2, line_number=4),
        ],
        class_names=["car", "bus"],
    )

    findings = ClassRule().validate(dataset)

    assert len(findings) == 2
    assert {finding.details["class_id"] for finding in findings} == {2, 99}
    assert {finding.details["line_number"] for finding in findings} == {2, 4}


def test_class_id_boundaries_are_handled_correctly() -> None:
    dataset = _dataset_with_annotations(
        [
            Annotation(0, 0.5, 0.5, 0.2, 0.2, line_number=1),
            Annotation(2, 0.5, 0.5, 0.2, 0.2, line_number=2),
            Annotation(3, 0.5, 0.5, 0.2, 0.2, line_number=3),
        ],
        class_names=["car", "bus", "truck"],
    )

    findings = ClassRule().validate(dataset)

    assert len(findings) == 1
    assert findings[0].details["class_id"] == 3
    assert findings[0].details["class_count"] == 3


def _dataset_with_annotations(
    annotations: list[Annotation],
    *,
    class_names: list[str],
) -> Dataset:
    return Dataset(
        root_path=Path("dataset"),
        class_names=class_names,
        items=[
            DatasetItem(
                item_id="train/images/a.jpg",
                image_path=Path("dataset/train/images/a.jpg"),
                label_path=Path("dataset/train/labels/a.txt"),
                split=DatasetSplit.TRAIN,
                image_exists=True,
                label_exists=True,
                annotations=annotations,
            )
        ],
    )
