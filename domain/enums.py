from enum import Enum

class DatasetSplit(str, Enum):
    TRAIN = "train"
    VAL = "val"
    TEST = "test"


class Severity(str, Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class RecommendedAction(str, Enum):
    IGNORE = "ignore"
    REVIEW = "review"
    FIX = "fix"
    REMOVE = "remove"


class FindingType(str, Enum):
    MISSING_IMAGE = "missing_image"
    MISSING_LABEL = "missing_label"
    CORRUPTED_IMAGE = "corrupted_image"
    UNSUPPORTED_IMAGE_FORMAT = "unsupported_image_format"
    UNREADABLE_ANNOTATION = "unreadable_annotation"
    EMPTY_ANNOTATION = "empty_annotation"
    EMPTY_ANNOTATION_LINE = "empty_annotation_line"
    INVALID_ANNOTATION_LINE = "invalid_annotation_line"
    INVALID_CLASS_ID = "invalid_class_id"
    BBOX_OUT_OF_BOUNDS = "bbox_out_of_bounds"
    INVALID_BBOX_DIMENSIONS = "invalid_bbox_dimensions"
    SPLIT_INCONSISTENCY = "split_inconsistency"
    DATASET_STATISTICS_WARNING = "dataset_statistics_warning"
    DUPLICATE_ITEM = "duplicate_item"
