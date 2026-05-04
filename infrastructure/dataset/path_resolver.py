from pathlib import Path

from domain.constants import DEFAULT_IMAGE_EXTENSION, LABEL_EXTENSION
from shared.path_utils import safe_relative_to

class PathResolver:
    def build_label_path_for_image(self, image_path: Path, labels_dir: Path) -> Path:
        return labels_dir / f"{image_path.stem}{LABEL_EXTENSION}"

    def find_image_for_label(self, label_path: Path, images_dir: Path) -> Path | None:
        for candidate in sorted(images_dir.iterdir()):
            if not candidate.is_file():
                continue
            if candidate.stem == label_path.stem:
                return candidate
        return None

    def expected_image_path_for_label(self, label_path: Path, images_dir: Path) -> Path:
        return images_dir / f"{label_path.stem}{DEFAULT_IMAGE_EXTENSION}"

    def build_item_id(self, root_path: Path, image_path: Path, label_path: Path | None = None) -> str:
        primary_path = image_path if image_path.exists() else label_path or image_path
        return safe_relative_to(primary_path, root_path)
