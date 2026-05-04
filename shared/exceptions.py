class DatasetValidatorError(Exception):
    """Base exception for application-level failures."""


class DatasetConfigurationError(DatasetValidatorError):
    """Raised when required dataset configuration is missing or invalid."""


class DatasetLayoutError(DatasetValidatorError):
    """Raised when dataset directories do not match supported YOLO layouts."""


class DatasetLoadingError(DatasetValidatorError):
    """Raised when the dataset cannot be loaded as a whole."""


class ImageReadError(DatasetValidatorError):
    """Raised by image reader adapters when an image cannot be decoded."""


class ReportWritingError(DatasetValidatorError):
    """Raised when an output report cannot be written."""
