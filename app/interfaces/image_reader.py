from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path

@dataclass(slots=True)
class ImageMetadata:
    width: int
    height: int
    format_name: str | None = None


class ImageReader(ABC):
    @abstractmethod
    def read_metadata(self, image_path: Path) -> ImageMetadata:
        pass
