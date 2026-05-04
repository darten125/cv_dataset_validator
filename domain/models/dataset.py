from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from domain.enums import DatasetSplit
from domain.models.annotation import Annotation, AnnotationParseIssue

@dataclass(slots=True)
class DatasetItem:
    item_id: str
    image_path: Path
    label_path: Path | None
    split: DatasetSplit

    image_exists: bool | None = None
    label_exists: bool | None = None

    image_width: int | None = None
    image_height: int | None = None
    image_format: str | None = None
    image_hash: str | None = None

    image_load_error: str | None = None
    label_load_error: str | None = None
    label_is_empty: bool = False

    annotations: list[Annotation] = field(default_factory=list)
    annotation_parse_issues: list[AnnotationParseIssue] = field(default_factory=list)


@dataclass(slots=True)
class Dataset:
    root_path: Path
    items: list[DatasetItem] = field(default_factory=list)
    class_names: list[str] = field(default_factory=list)
    layout_name: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
