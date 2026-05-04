from dataclasses import dataclass, field

from domain.enums import DatasetSplit

@dataclass(slots=True)
class DatasetSummary:
    total_images: int = 0
    total_labels: int = 0
    total_annotations: int = 0
    images_per_split: dict[DatasetSplit, int] = field(default_factory=dict)
    labels_per_split: dict[DatasetSplit, int] = field(default_factory=dict)
    annotations_per_split: dict[DatasetSplit, int] = field(default_factory=dict)
    class_distribution: dict[int, int] = field(default_factory=dict)
    class_names: list[str] = field(default_factory=list)
