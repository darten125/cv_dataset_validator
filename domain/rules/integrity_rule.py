from domain.constants import SUPPORTED_IMAGE_EXTENSIONS
from domain.enums import FindingType, Severity
from domain.models.dataset import Dataset
from domain.models.finding import Finding
from domain.rules.base_rule import BaseRule

class IntegrityRule(BaseRule):
    @property
    def rule_name(self) -> str:
        return "integrity"

    def validate(self, dataset: Dataset) -> list[Finding]:
        findings: list[Finding] = []

        for item in dataset.items:
            if item.image_exists is False:
                findings.append(
                    self._finding(
                        FindingType.MISSING_IMAGE,
                        Severity.CRITICAL,
                        "Image file referenced by the dataset index is missing.",
                        item_id=item.item_id,
                        split=item.split,
                        image_path=item.image_path,
                        label_path=item.label_path,
                    )
                )

            if item.label_exists is False:
                findings.append(
                    self._finding(
                        FindingType.MISSING_LABEL,
                        Severity.WARNING,
                        "Label file for the image is missing.",
                        item_id=item.item_id,
                        split=item.split,
                        image_path=item.image_path,
                        label_path=item.label_path,
                    )
                )

            extension = item.image_path.suffix.lower()
            if item.image_exists and extension not in SUPPORTED_IMAGE_EXTENSIONS:
                findings.append(
                    self._finding(
                        FindingType.UNSUPPORTED_IMAGE_FORMAT,
                        Severity.WARNING,
                        f"Unsupported image extension: {extension or '<none>'}.",
                        item_id=item.item_id,
                        split=item.split,
                        image_path=item.image_path,
                        label_path=item.label_path,
                        details={"extension": extension},
                    )
                )

            if (
                item.image_exists
                and item.image_load_error
                and extension in SUPPORTED_IMAGE_EXTENSIONS
            ):
                findings.append(
                    self._finding(
                        FindingType.CORRUPTED_IMAGE,
                        Severity.CRITICAL,
                        "Image cannot be opened or verified.",
                        item_id=item.item_id,
                        split=item.split,
                        image_path=item.image_path,
                        label_path=item.label_path,
                        details={"error": item.image_load_error},
                    )
                )

            if item.label_exists and item.label_load_error:
                findings.append(
                    self._finding(
                        FindingType.UNREADABLE_ANNOTATION,
                        Severity.CRITICAL,
                        "Annotation file cannot be read.",
                        item_id=item.item_id,
                        split=item.split,
                        image_path=item.image_path,
                        label_path=item.label_path,
                        details={"error": item.label_load_error},
                    )
                )

        return findings
