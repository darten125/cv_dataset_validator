from collections import Counter
from pathlib import Path

from domain.enums import DatasetSplit, FindingType
from domain.models.dataset import Dataset, DatasetItem
from domain.rules.integrity_rule import IntegrityRule

def test_valid_item_does_not_create_findings() -> None:
    dataset = _dataset(
        [
            _item(
                item_id="train/images/a.jpg",
                image_path=Path("dataset/train/images/a.jpg"),
                label_path=Path("dataset/train/labels/a.txt"),
                image_exists=True,
                label_exists=True,
            )
        ]
    )

    findings = IntegrityRule().validate(dataset)

    assert findings == []


def test_item_missing_both_image_and_label_reports_both_findings() -> None:
    dataset = _dataset(
        [
            _item(
                item_id="train/images/missing.jpg",
                image_path=Path("dataset/train/images/missing.jpg"),
                label_path=Path("dataset/train/labels/missing.txt"),
                image_exists=False,
                label_exists=False,
            )
        ]
    )

    findings = IntegrityRule().validate(dataset)

    assert _counts_by_type(findings) == {
        FindingType.MISSING_IMAGE: 1,
        FindingType.MISSING_LABEL: 1,
    }
    assert {finding.item_id for finding in findings} == {"train/images/missing.jpg"}


def test_supported_image_extensions_do_not_create_false_positive_findings() -> None:
    dataset = _dataset(
        [
            _item(
                item_id=f"train/images/a{extension}",
                image_path=Path(f"dataset/train/images/a{extension}"),
                label_path=Path(f"dataset/train/labels/a_{index}.txt"),
                image_exists=True,
                label_exists=True,
            )
            for index, extension in enumerate((".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"))
        ]
    )

    findings = IntegrityRule().validate(dataset)

    assert findings == []


def test_unsupported_image_extension_is_reported_without_corrupted_image_noise() -> None:
    dataset = _dataset(
        [
            _item(
                item_id="train/images/a.gif",
                image_path=Path("dataset/train/images/a.gif"),
                label_path=Path("dataset/train/labels/a.txt"),
                image_exists=True,
                label_exists=True,
                image_load_error="cannot decode",
            )
        ]
    )

    findings = IntegrityRule().validate(dataset)

    assert [finding.finding_type for finding in findings] == [
        FindingType.UNSUPPORTED_IMAGE_FORMAT
    ]
    assert findings[0].details["extension"] == ".gif"


def test_corrupted_supported_image_creates_corrupted_image_finding() -> None:
    dataset = _dataset(
        [
            _item(
                item_id="train/images/b.jpg",
                image_path=Path("dataset/train/images/b.jpg"),
                label_path=Path("dataset/train/labels/b.txt"),
                image_exists=True,
                label_exists=True,
                image_load_error="cannot identify image file",
            )
        ]
    )

    findings = IntegrityRule().validate(dataset)

    assert len(findings) == 1
    assert findings[0].finding_type == FindingType.CORRUPTED_IMAGE
    assert findings[0].details["error"] == "cannot identify image file"


def test_unreadable_annotation_file_creates_unreadable_annotation_finding() -> None:
    dataset = _dataset(
        [
            _item(
                item_id="train/images/a.jpg",
                image_path=Path("dataset/train/images/a.jpg"),
                label_path=Path("dataset/train/labels/a.txt"),
                image_exists=True,
                label_exists=True,
                label_load_error="permission denied",
            )
        ]
    )

    findings = IntegrityRule().validate(dataset)

    assert len(findings) == 1
    assert findings[0].finding_type == FindingType.UNREADABLE_ANNOTATION
    assert findings[0].details["error"] == "permission denied"


def _dataset(items: list[DatasetItem]) -> Dataset:
    return Dataset(root_path=Path("dataset"), class_names=["car"], items=items)


def _item(
    *,
    item_id: str,
    image_path: Path,
    label_path: Path,
    image_exists: bool,
    label_exists: bool,
    image_load_error: str | None = None,
    label_load_error: str | None = None,
) -> DatasetItem:
    return DatasetItem(
        item_id=item_id,
        image_path=image_path,
        label_path=label_path,
        split=DatasetSplit.TRAIN,
        image_exists=image_exists,
        label_exists=label_exists,
        image_load_error=image_load_error,
        label_load_error=label_load_error,
    )


def _counts_by_type(findings) -> dict[FindingType, int]:
    return dict(Counter(finding.finding_type for finding in findings))
