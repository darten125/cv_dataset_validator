from hashlib import sha256
from pathlib import Path

class ExactImageHasher:
    def sha256(self, image_path: Path) -> str:
        digest = sha256()
        with image_path.open("rb") as file:
            for chunk in iter(lambda: file.read(1024 * 1024), b""):
                digest.update(chunk)
        return digest.hexdigest()
