from collections.abc import Iterator
from pathlib import Path
import shutil
from uuid import uuid4

import pytest

@pytest.fixture
def tmp_path() -> Iterator[Path]:
    root = Path(__file__).resolve().parents[1] / "tmp_pytest_cases"
    root.mkdir(exist_ok=True)
    path = root / f"case_{uuid4().hex}"
    path.mkdir()
    try:
        yield path
    finally:
        shutil.rmtree(path, ignore_errors=True)
