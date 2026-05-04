from domain.enums import DatasetSplit

SUPPORTED_IMAGE_EXTENSIONS: frozenset[str] = frozenset(
    {
        ".bmp",
        ".jpeg",
        ".jpg",
        ".png",
        ".tif",
        ".tiff",
        ".webp",
    }
)

DEFAULT_IMAGE_EXTENSION = ".jpg"
LABEL_EXTENSION = ".txt"
DATA_YAML_FILENAME = "data.yaml"
YOLO_ANNOTATION_TOKEN_COUNT = 5
DEFAULT_TEXT_ENCODING = "utf-8"

SPLIT_ALIASES: dict[str, DatasetSplit] = {
    "train": DatasetSplit.TRAIN,
    "val": DatasetSplit.VAL,
    "valid": DatasetSplit.VAL,
    "test": DatasetSplit.TEST,
}

REQUIRED_SPLITS: tuple[DatasetSplit, ...] = (
    DatasetSplit.TRAIN,
    DatasetSplit.VAL,
)

OPTIONAL_SPLITS: tuple[DatasetSplit, ...] = (DatasetSplit.TEST,)
ALL_SPLITS: tuple[DatasetSplit, ...] = REQUIRED_SPLITS + OPTIONAL_SPLITS

MIN_OBJECTS_FOR_STATISTICS_WARNING = 1
CLASS_IMBALANCE_WARNING_RATIO = 10.0
