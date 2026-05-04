from pathlib import Path

from app.interfaces.dataset_loader import DatasetLoader
from app.interfaces.image_reader import ImageReader
from domain.constants import DEFAULT_TEXT_ENCODING, YOLO_ANNOTATION_TOKEN_COUNT
from domain.models.annotation import Annotation, AnnotationParseIssue
from domain.models.dataset import Dataset, DatasetItem
from infrastructure.dataset.dataset_index_builder import DatasetIndexBuilder
from infrastructure.dataset.layout_detector import LayoutDetector
from infrastructure.dataset.yaml_parser import YamlParser
from infrastructure.imaging.image_hashing import ExactImageHasher
from shared.exceptions import ImageReadError
from shared.path_utils import normalize_path

class YoloDatasetLoader(DatasetLoader):
    def __init__(
        self,
        layout_detector: LayoutDetector,
        yaml_parser: YamlParser,
        index_builder: DatasetIndexBuilder,
        image_reader: ImageReader,
        image_hasher: ExactImageHasher | None = None,
    ) -> None:
        self._layout_detector = layout_detector
        self._yaml_parser = yaml_parser
        self._index_builder = index_builder
        self._image_reader = image_reader
        self._image_hasher = image_hasher

    def load(self, dataset_path: Path) -> Dataset:
        root_path = normalize_path(dataset_path)
        metadata = self._yaml_parser.parse(root_path)
        layout_result = self._layout_detector.detect(root_path)
        index_entries = self._index_builder.build(root_path, layout_result)

        items: list[DatasetItem] = []
        for entry in index_entries:
            item = DatasetItem(
                item_id=entry.item_id,
                image_path=entry.image_path,
                label_path=entry.label_path,
                split=entry.split,
                image_exists=entry.image_exists,
                label_exists=entry.label_exists,
            )
            self._read_image_metadata(item)
            self._hash_image(item)
            self._parse_label_file(item)
            items.append(item)

        return Dataset(
            root_path=root_path,
            items=items,
            class_names=metadata.class_names,
            layout_name=layout_result.layout.value,
            metadata={
                "yaml": metadata.raw,
                "splits": {
                    split.value: {
                        "images_dir": split_paths.images_dir.as_posix(),
                        "labels_dir": split_paths.labels_dir.as_posix(),
                        "source_name": split_paths.source_name,
                    }
                    for split, split_paths in layout_result.splits.items()
                },
            },
        )

    def _read_image_metadata(self, item: DatasetItem) -> None:
        if not item.image_exists:
            return

        try:
            metadata = self._image_reader.read_metadata(item.image_path)
        except (ImageReadError, OSError) as error:
            item.image_load_error = str(error)
            return

        item.image_width = metadata.width
        item.image_height = metadata.height
        item.image_format = metadata.format_name

    def _hash_image(self, item: DatasetItem) -> None:
        if not item.image_exists or self._image_hasher is None:
            return

        try:
            item.image_hash = self._image_hasher.sha256(item.image_path)
        except OSError:
            return

    def _parse_label_file(self, item: DatasetItem) -> None:
        if item.label_path is None or not item.label_exists:
            return

        try:
            raw_text = item.label_path.read_text(encoding=DEFAULT_TEXT_ENCODING)
        except (OSError, UnicodeDecodeError) as error:
            item.label_load_error = str(error)
            return

        if raw_text == "":
            item.label_is_empty = True
            return

        annotations: list[Annotation] = []
        parse_issues: list[AnnotationParseIssue] = []

        for line_number, raw_line in enumerate(raw_text.splitlines(), start=1):
            stripped_line = raw_line.strip()
            if stripped_line == "":
                parse_issues.append(
                    AnnotationParseIssue(
                        line_number=line_number,
                        raw_line=raw_line,
                        message="Annotation file contains an empty line.",
                        reason="empty_line",
                    )
                )
                continue

            parts = stripped_line.split()
            if len(parts) != YOLO_ANNOTATION_TOKEN_COUNT:
                parse_issues.append(
                    AnnotationParseIssue(
                        line_number=line_number,
                        raw_line=raw_line,
                        message=(
                            "Invalid YOLO annotation line: expected "
                            f"{YOLO_ANNOTATION_TOKEN_COUNT} tokens, got {len(parts)}."
                        ),
                        reason="invalid_token_count",
                    )
                )
                continue

            try:
                class_id = int(parts[0])
                x_center = float(parts[1])
                y_center = float(parts[2])
                width = float(parts[3])
                height = float(parts[4])
            except ValueError:
                parse_issues.append(
                    AnnotationParseIssue(
                        line_number=line_number,
                        raw_line=raw_line,
                        message="Invalid YOLO annotation line: values must be numeric.",
                        reason="non_numeric_value",
                    )
                )
                continue

            annotations.append(
                Annotation(
                    class_id=class_id,
                    x_center=x_center,
                    y_center=y_center,
                    width=width,
                    height=height,
                    raw_line=raw_line,
                    line_number=line_number,
                )
            )

        item.annotations = annotations
        item.annotation_parse_issues = parse_issues
        item.label_is_empty = not annotations and not parse_issues
