from pathlib import Path

from PIL import Image

from shared.file_utils import ensure_directory

class PreviewGenerator:
    def generate(
        self,
        image_path: Path,
        output_dir: Path,
        max_size: tuple[int, int] = (480, 480),
    ) -> Path | None:
        if not image_path.exists():
            return None

        ensure_directory(output_dir)
        preview_path = output_dir / f"{image_path.stem}_preview.jpg"
        try:
            with Image.open(image_path) as image:
                image.thumbnail(max_size)
                image.convert("RGB").save(preview_path, "JPEG", quality=85)
        except OSError:
            return None
        return preview_path
