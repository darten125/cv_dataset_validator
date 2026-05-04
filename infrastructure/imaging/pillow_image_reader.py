from pathlib import Path

from PIL import Image, UnidentifiedImageError

from app.interfaces.image_reader import ImageMetadata, ImageReader
from shared.exceptions import ImageReadError

class PillowImageReader(ImageReader):
    def read_metadata(self, image_path: Path) -> ImageMetadata:
        try:
            with Image.open(image_path) as image:
                width, height = image.size
                format_name = image.format
                image.verify()
        except (UnidentifiedImageError, OSError) as error:
            raise ImageReadError(str(error)) from error

        return ImageMetadata(width=width, height=height, format_name=format_name)
