from dataclasses import dataclass, field
from pathlib import Path

@dataclass(slots=True)
class AuditRunRequest:
    dataset_path: Path
    output_dir: Path | None = None
    report_formats: tuple[str, ...] = field(default_factory=tuple)


@dataclass(slots=True)
class AuditRunResponse:
    report_paths: list[Path] = field(default_factory=list)
