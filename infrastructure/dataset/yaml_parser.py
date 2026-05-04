from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from domain.constants import DATA_YAML_FILENAME
from shared.exceptions import DatasetConfigurationError

@dataclass(slots=True)
class YoloDatasetMetadata:
    class_names: list[str]
    raw: dict[str, Any] = field(default_factory=dict)


class YamlParser:
    def parse(self, dataset_path: Path) -> YoloDatasetMetadata:
        yaml_path = dataset_path / DATA_YAML_FILENAME

        if not yaml_path.exists():
            raise DatasetConfigurationError(f"data.yaml was not found in: {dataset_path}")

        if not yaml_path.is_file():
            raise DatasetConfigurationError(f"data.yaml is not a file: {yaml_path}")

        try:
            with yaml_path.open("r", encoding="utf-8") as file:
                data = yaml.safe_load(file)
        except OSError as error:
            raise DatasetConfigurationError(f"Unable to read data.yaml: {error}") from error
        except yaml.YAMLError as error:
            raise DatasetConfigurationError(f"Invalid YAML in data.yaml: {error}") from error

        if not isinstance(data, dict):
            raise DatasetConfigurationError(
                "Invalid data.yaml format: expected a mapping at the root level."
            )

        class_names = self._parse_class_names(data)
        if not class_names:
            raise DatasetConfigurationError("Invalid data.yaml format: 'names' must not be empty.")

        declared_count = data.get("nc")
        if declared_count is not None:
            try:
                normalized_count = int(declared_count)
            except (TypeError, ValueError) as error:
                raise DatasetConfigurationError(
                    "Invalid data.yaml format: 'nc' must be integer-like."
                ) from error

            if normalized_count != len(class_names):
                raise DatasetConfigurationError(
                    "Invalid data.yaml format: 'nc' does not match the number of class names."
                )

        return YoloDatasetMetadata(class_names=class_names, raw=data)

    def parse_class_names(self, dataset_path: Path) -> list[str]:
        return self.parse(dataset_path).class_names

    def _parse_class_names(self, data: dict[str, Any]) -> list[str]:
        names = data.get("names")
        if names is None:
            raise DatasetConfigurationError("Invalid data.yaml format: 'names' field is missing.")

        if isinstance(names, list):
            if not all(isinstance(name, str) for name in names):
                raise DatasetConfigurationError(
                    "Invalid data.yaml format: all items in 'names' must be strings."
                )
            return names

        if isinstance(names, dict):
            try:
                sorted_items = sorted(names.items(), key=lambda item: int(item[0]))
            except (TypeError, ValueError) as error:
                raise DatasetConfigurationError(
                    "Invalid data.yaml format: 'names' dict keys must be integer-like."
                ) from error

            class_names: list[str] = []
            for _, value in sorted_items:
                if not isinstance(value, str):
                    raise DatasetConfigurationError(
                        "Invalid data.yaml format: all values in 'names' dict must be strings."
                    )
                class_names.append(value)

            return class_names

        raise DatasetConfigurationError(
            "Invalid data.yaml format: 'names' must be either a list[str] or dict[int, str]."
        )
