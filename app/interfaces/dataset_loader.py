from abc import ABC, abstractmethod
from pathlib import Path

from domain.models.dataset import Dataset

class DatasetLoader(ABC):
    @abstractmethod
    def load(self, dataset_path: Path) -> Dataset:
        pass
