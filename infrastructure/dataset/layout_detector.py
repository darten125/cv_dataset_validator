from dataclasses import dataclass
from enum import Enum
from pathlib import Path

from domain.enums import DatasetSplit
from shared.exceptions import DatasetLayoutError

class DatasetLayout(str, Enum):
    SPLIT_FIRST = "split_first"
    IMAGES_LABELS_FIRST = "images_labels_first"


@dataclass(slots=True)
class SplitPaths:
    images_dir: Path
    labels_dir: Path
    source_name: str


@dataclass(slots=True)
class LayoutDetectionResult:
    layout: DatasetLayout
    splits: dict[DatasetSplit, SplitPaths]


class LayoutDetector:
    def detect(self, dataset_path: Path) -> LayoutDetectionResult:
        if not dataset_path.exists():
            raise DatasetLayoutError(f"Dataset path does not exist: {dataset_path}")

        if not dataset_path.is_dir():
            raise DatasetLayoutError(f"Dataset path is not a directory: {dataset_path}")

        split_first_result = self._detect_split_first_layout(dataset_path)
        if split_first_result is not None:
            return split_first_result

        images_labels_first_result = self._detect_images_labels_first_layout(dataset_path)
        if images_labels_first_result is not None:
            return images_labels_first_result

        raise DatasetLayoutError(
            "Unsupported dataset layout. Expected either "
            "'train/images + train/labels' layout or "
            "'images/train + labels/train' layout."
        )

    def _detect_split_first_layout(self, dataset_path: Path) -> LayoutDetectionResult | None:
        splits: dict[DatasetSplit, SplitPaths] = {}
        for split, source_names in self._source_names_by_split().items():
            split_paths = self._find_split_first_paths(dataset_path, source_names)
            if split_paths is not None:
                splits[split] = split_paths

        if DatasetSplit.TRAIN in splits and DatasetSplit.VAL in splits:
            return LayoutDetectionResult(layout=DatasetLayout.SPLIT_FIRST, splits=splits)

        return None

    def _detect_images_labels_first_layout(self, dataset_path: Path) -> LayoutDetectionResult | None:
        images_dir = dataset_path / "images"
        labels_dir = dataset_path / "labels"

        if not images_dir.is_dir() or not labels_dir.is_dir():
            return None

        splits: dict[DatasetSplit, SplitPaths] = {}
        for split, source_names in self._source_names_by_split().items():
            split_paths = self._find_images_labels_first_paths(
                images_dir=images_dir,
                labels_dir=labels_dir,
                source_names=source_names,
            )
            if split_paths is not None:
                splits[split] = split_paths

        if DatasetSplit.TRAIN in splits and DatasetSplit.VAL in splits:
            return LayoutDetectionResult(layout=DatasetLayout.IMAGES_LABELS_FIRST, splits=splits)

        return None

    def _source_names_by_split(self) -> dict[DatasetSplit, tuple[str, ...]]:
        return {
            DatasetSplit.TRAIN: ("train",),
            DatasetSplit.VAL: ("val", "valid"),
            DatasetSplit.TEST: ("test",),
        }

    def _find_split_first_paths(
        self,
        dataset_path: Path,
        source_names: tuple[str, ...],
    ) -> SplitPaths | None:
        for source_name in source_names:
            split_dir = dataset_path / source_name
            images_dir = split_dir / "images"
            labels_dir = split_dir / "labels"
            if images_dir.is_dir() and labels_dir.is_dir():
                return SplitPaths(images_dir=images_dir, labels_dir=labels_dir, source_name=source_name)
        return None

    def _find_images_labels_first_paths(
        self,
        images_dir: Path,
        labels_dir: Path,
        source_names: tuple[str, ...],
    ) -> SplitPaths | None:
        for source_name in source_names:
            split_images_dir = images_dir / source_name
            split_labels_dir = labels_dir / source_name
            if split_images_dir.is_dir() and split_labels_dir.is_dir():
                return SplitPaths(
                    images_dir=split_images_dir,
                    labels_dir=split_labels_dir,
                    source_name=source_name,
                )
        return None
