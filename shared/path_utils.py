from pathlib import Path

def normalize_path(path: Path) -> Path:
    return path.expanduser().resolve()


def safe_relative_to(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()
