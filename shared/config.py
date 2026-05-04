from dataclasses import dataclass, field
from pathlib import Path

@dataclass(slots=True)
class AppConfig:
    dataset_path: Path
    output_dir: Path = Path("outputs")
    report_formats: tuple[str, ...] = field(default_factory=lambda: ("json", "csv", "html"))
