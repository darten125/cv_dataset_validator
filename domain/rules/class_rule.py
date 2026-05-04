from domain.enums import FindingType, Severity
from domain.models.dataset import Dataset
from domain.models.finding import Finding
from domain.rules.base_rule import BaseRule

class ClassRule(BaseRule):
    @property
    def rule_name(self) -> str:
        return "class"

    def validate(self, dataset: Dataset) -> list[Finding]:
        findings: list[Finding] = []
        class_count = len(dataset.class_names)

        for item in dataset.items:
            for annotation in item.annotations:
                if annotation.class_id < 0 or annotation.class_id >= class_count:
                    findings.append(
                        self._finding(
                            FindingType.INVALID_CLASS_ID,
                            Severity.CRITICAL,
                            "Annotation class_id is outside the classes declared in data.yaml.",
                            item_id=item.item_id,
                            split=item.split,
                            image_path=item.image_path,
                            label_path=item.label_path,
                            details={
                                "class_id": annotation.class_id,
                                "class_count": class_count,
                                "line_number": annotation.line_number,
                                "raw_line": annotation.raw_line,
                            },
                        )
                    )

        return findings
