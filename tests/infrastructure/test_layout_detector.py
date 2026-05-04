from collections.abc import Callable

from domain.enums import DatasetSplit
from infrastructure.dataset.layout_detector import DatasetLayout, LayoutDetector
from shared.exceptions import DatasetLayoutError

def test_detects_split_first_layout_with_train_val_and_test(tmp_path) -> None:
    _create_split_first_layout(tmp_path, splits=("train", "val", "test"))

    result = LayoutDetector().detect(tmp_path)

    assert result.layout == DatasetLayout.SPLIT_FIRST
    assert set(result.splits) == {DatasetSplit.TRAIN, DatasetSplit.VAL, DatasetSplit.TEST}
    assert result.splits[DatasetSplit.TRAIN].images_dir == tmp_path / "train" / "images"
    assert result.splits[DatasetSplit.VAL].source_name == "val"
    assert result.splits[DatasetSplit.TEST].labels_dir == tmp_path / "test" / "labels"


def test_detects_images_labels_first_layout(tmp_path) -> None:
    _create_images_labels_first_layout(tmp_path, splits=("train", "val", "test"))

    result = LayoutDetector().detect(tmp_path)

    assert result.layout == DatasetLayout.IMAGES_LABELS_FIRST
    assert set(result.splits) == {DatasetSplit.TRAIN, DatasetSplit.VAL, DatasetSplit.TEST}
    assert result.splits[DatasetSplit.TRAIN].images_dir == tmp_path / "images" / "train"
    assert result.splits[DatasetSplit.VAL].labels_dir == tmp_path / "labels" / "val"


def test_valid_alias_is_normalized_to_val_for_split_first_layout(tmp_path) -> None:
    _create_split_first_layout(tmp_path, splits=("train", "valid"))

    result = LayoutDetector().detect(tmp_path)

    assert result.layout == DatasetLayout.SPLIT_FIRST
    assert DatasetSplit.VAL in result.splits
    assert result.splits[DatasetSplit.VAL].source_name == "valid"


def test_valid_alias_is_normalized_to_val_for_images_labels_first_layout(tmp_path) -> None:
    _create_images_labels_first_layout(tmp_path, splits=("train", "valid"))

    result = LayoutDetector().detect(tmp_path)

    assert result.layout == DatasetLayout.IMAGES_LABELS_FIRST
    assert DatasetSplit.VAL in result.splits
    assert result.splits[DatasetSplit.VAL].source_name == "valid"


def test_invalid_structure_raises_layout_error(tmp_path) -> None:
    (tmp_path / "images").mkdir()

    error = _assert_raises(DatasetLayoutError, lambda: LayoutDetector().detect(tmp_path))

    assert "Unsupported dataset layout" in str(error)


def test_missing_expected_label_directory_raises_layout_error(tmp_path) -> None:
    (tmp_path / "train" / "images").mkdir(parents=True)
    (tmp_path / "val" / "images").mkdir(parents=True)
    (tmp_path / "val" / "labels").mkdir(parents=True)

    error = _assert_raises(DatasetLayoutError, lambda: LayoutDetector().detect(tmp_path))

    assert "Unsupported dataset layout" in str(error)


def test_conflicting_layouts_are_resolved_by_split_first_precedence(tmp_path) -> None:
    _create_split_first_layout(tmp_path, splits=("train", "val"))
    _create_images_labels_first_layout(tmp_path, splits=("train", "val"))

    result = LayoutDetector().detect(tmp_path)

    assert result.layout == DatasetLayout.SPLIT_FIRST
    assert result.splits[DatasetSplit.TRAIN].images_dir == tmp_path / "train" / "images"


def test_when_val_and_valid_both_exist_val_is_preferred(tmp_path) -> None:
    _create_split_first_layout(tmp_path, splits=("train", "val", "valid"))

    result = LayoutDetector().detect(tmp_path)

    assert result.splits[DatasetSplit.VAL].source_name == "val"


def _create_split_first_layout(root, *, splits: tuple[str, ...]) -> None:
    for split in splits:
        (root / split / "images").mkdir(parents=True, exist_ok=True)
        (root / split / "labels").mkdir(parents=True, exist_ok=True)


def _create_images_labels_first_layout(root, *, splits: tuple[str, ...]) -> None:
    for split in splits:
        (root / "images" / split).mkdir(parents=True, exist_ok=True)
        (root / "labels" / split).mkdir(parents=True, exist_ok=True)


def _assert_raises(expected_error: type[Exception], action: Callable[[], object]) -> Exception:
    try:
        action()
    except expected_error as error:
        return error
    raise AssertionError(f"Expected {expected_error.__name__} to be raised.")
