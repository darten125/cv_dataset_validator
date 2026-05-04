from dataclasses import dataclass
from pathlib import Path

from domain.constants import LABEL_EXTENSION
from domain.enums import DatasetSplit
from infrastructure.dataset.layout_detector import LayoutDetectionResult
from infrastructure.dataset.path_resolver import PathResolver

@dataclass(slots=True)
class DatasetIndexEntry:
    item_id: str
    split: DatasetSplit
    image_path: Path
    label_path: Path
    image_exists: bool
    label_exists: bool


class DatasetIndexBuilder:
    def __init__(self, path_resolver: PathResolver) -> None:
        self._path_resolver = path_resolver

    def build(self, root_path: Path, layout_result: LayoutDetectionResult) -> list[DatasetIndexEntry]:
        entries: list[DatasetIndexEntry] = []

        for split, split_paths in layout_result.splits.items():
            by_stem: dict[str, DatasetIndexEntry] = {}

            for image_path in sorted(split_paths.images_dir.iterdir()):
                if not image_path.is_file():
                    continue
                label_path = self._path_resolver.build_label_path_for_image(
                    image_path=image_path,
                    labels_dir=split_paths.labels_dir,
                )
                entry = DatasetIndexEntry(
                    item_id=self._path_resolver.build_item_id(root_path, image_path, label_path),
                    split=split,
                    image_path=image_path,
                    label_path=label_path,
                    image_exists=True,
                    label_exists=label_path.exists(),
                )
                by_stem[image_path.stem] = entry

            for label_path in sorted(split_paths.labels_dir.glob(f"*{LABEL_EXTENSION}")):
                if label_path.stem in by_stem:
                    continue
                image_path = self._path_resolver.find_image_for_label(
                    label_path=label_path,
                    images_dir=split_paths.images_dir,
                )
                if image_path is None:
                    image_path = self._path_resolver.expected_image_path_for_label(
                        label_path=label_path,
                        images_dir=split_paths.images_dir,
                    )
                by_stem[label_path.stem] = DatasetIndexEntry(
                    item_id=self._path_resolver.build_item_id(root_path, image_path, label_path),
                    split=split,
                    image_path=image_path,
                    label_path=label_path,
                    image_exists=image_path.exists(),
                    label_exists=True,
                )

            entries.extend(by_stem.values())

        return sorted(entries, key=lambda entry: (entry.split.value, entry.item_id))
