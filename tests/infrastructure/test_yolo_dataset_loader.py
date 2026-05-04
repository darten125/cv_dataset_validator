from collections import Counter
from collections.abc import Callable
from pathlib import Path

from PIL import Image

from domain.enums import DatasetSplit
from infrastructure.dataset.dataset_index_builder import DatasetIndexBuilder
from infrastructure.dataset.layout_detector import LayoutDetector
from infrastructure.dataset.path_resolver import PathResolver
from infrastructure.dataset.yaml_parser import YamlParser
from infrastructure.dataset.yolo_dataset_loader import YoloDatasetLoader
from infrastructure.imaging.image_hashing import ExactImageHasher
from infrastructure.imaging.pillow_image_reader import PillowImageReader
from shared.exceptions import DatasetConfigurationError

def test_loads_valid_split_first_dataset_without_loader_level_errors(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car", "bus"])
    _create_split_first_layout(tmp_path, splits=("train", "val"))
    _add_image_with_label(tmp_path, "train", "a", "0 0.5 0.5 0.2 0.2\n")
    _add_image_with_label(tmp_path, "val", "b", "1 0.5 0.5 0.3 0.3\n")

    dataset = _build_loader().load(tmp_path)

    assert dataset.layout_name == "split_first"
    assert dataset.class_names == ["car", "bus"]
    assert len(dataset.items) == 2
    assert all(item.image_exists for item in dataset.items)
    assert all(item.label_exists for item in dataset.items)
    assert all(item.image_load_error is None for item in dataset.items)
    assert all(item.label_load_error is None for item in dataset.items)
    assert all(item.annotation_parse_issues == [] for item in dataset.items)
    assert [len(item.annotations) for item in dataset.items] == [1, 1]


def test_loads_images_labels_first_dataset(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_images_labels_first_layout(tmp_path, splits=("train", "val"))
    _add_image_with_label(tmp_path, "train", "a", "0 0.5 0.5 0.2 0.2\n", layout="images_first")
    _add_image_with_label(tmp_path, "val", "b", "0 0.5 0.5 0.2 0.2\n", layout="images_first")

    dataset = _build_loader().load(tmp_path)

    assert dataset.layout_name == "images_labels_first"
    assert {item.split for item in dataset.items} == {DatasetSplit.TRAIN, DatasetSplit.VAL}
    assert all("images/" in item.item_id for item in dataset.items)


def test_loads_valid_alias_as_val_split(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_split_first_layout(tmp_path, splits=("train", "valid"))
    _add_image_with_label(tmp_path, "train", "a", "0 0.5 0.5 0.2 0.2\n")
    _add_image_with_label(tmp_path, "valid", "b", "0 0.5 0.5 0.2 0.2\n")

    dataset = _build_loader().load(tmp_path)

    valid_item = next(item for item in dataset.items if item.item_id == "valid/images/b.jpg")
    assert valid_item.split == DatasetSplit.VAL
    assert dataset.metadata["splits"]["val"]["source_name"] == "valid"


def test_missing_data_yaml_raises_configuration_error(tmp_path: Path) -> None:
    _create_split_first_layout(tmp_path, splits=("train", "val"))

    error = _assert_raises(DatasetConfigurationError, lambda: _build_loader().load(tmp_path))

    assert "data.yaml was not found" in str(error)


def test_empty_label_file_is_preserved_as_empty_annotation_state(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_split_first_layout(tmp_path, splits=("train", "val"))
    _save_image(tmp_path / "train" / "images" / "empty.jpg")
    (tmp_path / "train" / "labels" / "empty.txt").write_text("", encoding="utf-8")

    dataset = _build_loader().load(tmp_path)
    item = _single_item(dataset.items)

    assert item.label_is_empty is True
    assert item.annotations == []
    assert item.annotation_parse_issues == []
    assert item.label_load_error is None


def test_corrupted_image_does_not_break_loading_and_records_image_error(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_split_first_layout(tmp_path, splits=("train", "val"))
    (tmp_path / "train" / "images" / "broken.jpg").write_bytes(b"not an image")
    (tmp_path / "train" / "labels" / "broken.txt").write_text(
        "0 0.5 0.5 0.2 0.2\n",
        encoding="utf-8",
    )

    dataset = _build_loader().load(tmp_path)
    item = _single_item(dataset.items)

    assert item.image_exists is True
    assert item.image_width is None
    assert item.image_load_error
    assert len(item.annotations) == 1


def test_orphan_label_creates_dataset_item_with_missing_image_state(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_split_first_layout(tmp_path, splits=("train", "val"))
    (tmp_path / "train" / "labels" / "orphan.txt").write_text(
        "0 0.5 0.5 0.2 0.2\n",
        encoding="utf-8",
    )

    dataset = _build_loader().load(tmp_path)
    item = _single_item(dataset.items)

    assert item.item_id == "train/labels/orphan.txt"
    assert item.image_path == tmp_path / "train" / "images" / "orphan.jpg"
    assert item.image_exists is False
    assert item.label_exists is True
    assert len(item.annotations) == 1


def test_image_without_label_creates_item_with_missing_label_state(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_split_first_layout(tmp_path, splits=("train", "val"))
    _save_image(tmp_path / "train" / "images" / "unlabeled.jpg")

    dataset = _build_loader().load(tmp_path)
    item = _single_item(dataset.items)

    assert item.image_exists is True
    assert item.label_exists is False
    assert item.label_path == tmp_path / "train" / "labels" / "unlabeled.txt"
    assert item.annotations == []


def test_multiple_splits_are_loaded_with_normalized_split_assignment(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_split_first_layout(tmp_path, splits=("train", "val", "test"))
    _add_image_with_label(tmp_path, "train", "a", "0 0.5 0.5 0.2 0.2\n")
    _add_image_with_label(tmp_path, "val", "b", "0 0.5 0.5 0.2 0.2\n")
    _add_image_with_label(tmp_path, "test", "c", "0 0.5 0.5 0.2 0.2\n")

    dataset = _build_loader().load(tmp_path)

    assert Counter(item.split for item in dataset.items) == {
        DatasetSplit.TRAIN: 1,
        DatasetSplit.VAL: 1,
        DatasetSplit.TEST: 1,
    }


def test_parse_issue_in_one_file_does_not_break_loading_other_items(tmp_path: Path) -> None:
    _write_yaml(tmp_path, ["car"])
    _create_split_first_layout(tmp_path, splits=("train", "val"))
    _add_image_with_label(tmp_path, "train", "bad", "0 0.5\n")
    _add_image_with_label(tmp_path, "train", "good", "0 0.5 0.5 0.2 0.2\n")

    dataset = _build_loader().load(tmp_path)
    bad_item = next(item for item in dataset.items if item.item_id == "train/images/bad.jpg")
    good_item = next(item for item in dataset.items if item.item_id == "train/images/good.jpg")

    assert bad_item.annotations == []
    assert len(bad_item.annotation_parse_issues) == 1
    assert bad_item.label_load_error is None
    assert len(good_item.annotations) == 1
    assert good_item.annotation_parse_issues == []


def _build_loader() -> YoloDatasetLoader:
    path_resolver = PathResolver()
    return YoloDatasetLoader(
        layout_detector=LayoutDetector(),
        yaml_parser=YamlParser(),
        index_builder=DatasetIndexBuilder(path_resolver),
        image_reader=PillowImageReader(),
        image_hasher=ExactImageHasher(),
    )


def _write_yaml(root: Path, class_names: list[str]) -> None:
    names = ", ".join(class_names)
    (root / "data.yaml").write_text(
        f"names: [{names}]\nnc: {len(class_names)}\n",
        encoding="utf-8",
    )


def _create_split_first_layout(root: Path, *, splits: tuple[str, ...]) -> None:
    for split in splits:
        (root / split / "images").mkdir(parents=True, exist_ok=True)
        (root / split / "labels").mkdir(parents=True, exist_ok=True)


def _create_images_labels_first_layout(root: Path, *, splits: tuple[str, ...]) -> None:
    for split in splits:
        (root / "images" / split).mkdir(parents=True, exist_ok=True)
        (root / "labels" / split).mkdir(parents=True, exist_ok=True)


def _add_image_with_label(
    root: Path,
    split: str,
    stem: str,
    label_text: str,
    *,
    layout: str = "split_first",
) -> None:
    if layout == "split_first":
        image_path = root / split / "images" / f"{stem}.jpg"
        label_path = root / split / "labels" / f"{stem}.txt"
    else:
        image_path = root / "images" / split / f"{stem}.jpg"
        label_path = root / "labels" / split / f"{stem}.txt"

    _save_image(image_path)
    label_path.write_text(label_text, encoding="utf-8")


def _save_image(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (32, 24), color=(255, 0, 0)).save(path)


def _single_item(items):
    assert len(items) == 1
    return items[0]


def _assert_raises(expected_error: type[Exception], action: Callable[[], object]) -> Exception:
    try:
        action()
    except expected_error as error:
        return error
    raise AssertionError(f"Expected {expected_error.__name__} to be raised.")
