from collections.abc import Callable
from pathlib import Path

from app.interfaces.dataset_loader import DatasetLoader
from app.interfaces.report_writer import ReportWriter
from app.services.audit_service import AuditService
from app.services.finding_aggregator import FindingAggregator
from app.services.rule_registry import RuleRegistry
from app.use_cases.run_audit import RunAuditUseCase
from domain.enums import DatasetSplit, FindingType, Severity
from domain.models.annotation import Annotation
from domain.models.audit_result import AuditResult
from domain.models.dataset import Dataset, DatasetItem
from domain.models.finding import Finding
from domain.rules.base_rule import BaseRule
from domain.rules.integrity_rule import IntegrityRule
from shared.exceptions import DatasetConfigurationError

def test_use_case_without_report_writers_returns_result_and_empty_report_paths() -> None:
    use_case = _use_case(
        dataset=_valid_dataset(),
        rules=[NoopRule()],
        writers=[],
    )

    result = use_case.execute(Path("dataset"))

    assert result.total_findings == 0
    assert result.dataset_summary.total_images == 1
    assert result.dataset_summary.total_labels == 1
    assert result.dataset_summary.total_annotations == 1
    assert use_case.last_response.report_paths == []


def test_multiple_report_writers_are_called_and_paths_are_collected(tmp_path: Path) -> None:
    writers = [RecordingReportWriter("json"), RecordingReportWriter("csv")]
    use_case = _use_case(
        dataset=_dataset_missing_label(),
        rules=[IntegrityRule()],
        writers=writers,
    )

    result = use_case.execute(Path("dataset"), tmp_path)

    assert result.total_findings == 1
    assert [writer.written_result for writer in writers] == [result, result]
    assert use_case.last_response.report_paths == [
        tmp_path / "json_report.txt",
        tmp_path / "csv_report.txt",
    ]


def test_loader_exception_is_not_swallowed_by_use_case() -> None:
    use_case = RunAuditUseCase(
        dataset_loader=FailingDatasetLoader(DatasetConfigurationError("data.yaml was not found")),
        audit_service=_audit_service([NoopRule()]),
        report_writers=[],
    )

    error = _assert_raises(DatasetConfigurationError, lambda: use_case.execute(Path("dataset")))

    assert "data.yaml was not found" in str(error)


def test_audit_without_findings_has_zero_counters_and_summary() -> None:
    use_case = _use_case(
        dataset=_valid_dataset(),
        rules=[NoopRule()],
        writers=[],
    )

    result = use_case.execute(Path("dataset"))

    assert result.findings == []
    assert result.summary == {
        "total_findings": 0,
        "dataset_level_findings": 0,
        "item_level_findings": 0,
    }
    assert all(count == 0 for count in result.findings_by_severity.values())


def test_multiple_rules_findings_are_aggregated_by_type_severity_and_scope() -> None:
    use_case = _use_case(
        dataset=_valid_dataset(),
        rules=[
            StaticFindingRule(
                "rule_a",
                FindingType.MISSING_LABEL,
                Severity.WARNING,
                item_id="train/images/a.jpg",
            ),
            StaticFindingRule(
                "rule_b",
                FindingType.DATASET_STATISTICS_WARNING,
                Severity.CRITICAL,
                item_id=None,
            ),
        ],
        writers=[],
    )

    result = use_case.execute(Path("dataset"))

    assert result.total_findings == 2
    assert result.findings_by_type == {
        FindingType.MISSING_LABEL: 1,
        FindingType.DATASET_STATISTICS_WARNING: 1,
    }
    assert result.findings_by_severity[Severity.WARNING] == 1
    assert result.findings_by_severity[Severity.CRITICAL] == 1
    assert result.summary["item_level_findings"] == 1
    assert result.summary["dataset_level_findings"] == 1


def test_report_writer_receives_aggregated_result_with_expected_findings(tmp_path: Path) -> None:
    writer = RecordingReportWriter("html")
    use_case = _use_case(
        dataset=_dataset_missing_label(),
        rules=[IntegrityRule()],
        writers=[writer],
    )

    result = use_case.execute(Path("dataset"), tmp_path)

    assert writer.written_result is result
    assert writer.written_result.findings[0].finding_type == FindingType.MISSING_LABEL
    assert use_case.last_response.report_paths == [tmp_path / "html_report.txt"]


class StaticDatasetLoader(DatasetLoader):
    def __init__(self, dataset: Dataset) -> None:
        self.dataset = dataset

    def load(self, dataset_path: Path) -> Dataset:
        return self.dataset


class FailingDatasetLoader(DatasetLoader):
    def __init__(self, error: Exception) -> None:
        self.error = error

    def load(self, dataset_path: Path) -> Dataset:
        raise self.error


class RecordingReportWriter(ReportWriter):
    def __init__(self, format_name: str) -> None:
        self._format_name = format_name
        self.written_result: AuditResult | None = None

    @property
    def format_name(self) -> str:
        return self._format_name

    def write(self, result: AuditResult, output_dir: Path) -> Path:
        self.written_result = result
        return output_dir / f"{self._format_name}_report.txt"


class NoopRule(BaseRule):
    @property
    def rule_name(self) -> str:
        return "noop"

    def validate(self, dataset: Dataset) -> list[Finding]:
        return []


class StaticFindingRule(BaseRule):
    def __init__(
        self,
        rule_name: str,
        finding_type: FindingType,
        severity: Severity,
        *,
        item_id: str | None,
    ) -> None:
        super().__init__()
        self._rule_name = rule_name
        self._finding_type = finding_type
        self._severity = severity
        self._item_id = item_id

    @property
    def rule_name(self) -> str:
        return self._rule_name

    def validate(self, dataset: Dataset) -> list[Finding]:
        return [
            self._finding(
                self._finding_type,
                self._severity,
                f"{self._finding_type.value} from {self.rule_name}",
                item_id=self._item_id,
                split=DatasetSplit.TRAIN if self._item_id else None,
            )
        ]


def _use_case(
    *,
    dataset: Dataset,
    rules: list[BaseRule],
    writers: list[ReportWriter],
) -> RunAuditUseCase:
    return RunAuditUseCase(
        dataset_loader=StaticDatasetLoader(dataset),
        audit_service=_audit_service(rules),
        report_writers=writers,
    )


def _audit_service(rules: list[BaseRule]) -> AuditService:
    return AuditService(
        rule_registry=RuleRegistry(rules),
        finding_aggregator=FindingAggregator(),
    )


def _valid_dataset() -> Dataset:
    return Dataset(
        root_path=Path("dataset"),
        class_names=["car"],
        items=[
            DatasetItem(
                item_id="train/images/a.jpg",
                image_path=Path("dataset/train/images/a.jpg"),
                label_path=Path("dataset/train/labels/a.txt"),
                split=DatasetSplit.TRAIN,
                image_exists=True,
                label_exists=True,
                annotations=[Annotation(0, 0.5, 0.5, 0.2, 0.2, line_number=1)],
            )
        ],
    )


def _dataset_missing_label() -> Dataset:
    return Dataset(
        root_path=Path("dataset"),
        class_names=["car"],
        items=[
            DatasetItem(
                item_id="train/images/a.jpg",
                image_path=Path("dataset/train/images/a.jpg"),
                label_path=Path("dataset/train/labels/a.txt"),
                split=DatasetSplit.TRAIN,
                image_exists=True,
                label_exists=False,
            )
        ],
    )


def _assert_raises(expected_error: type[Exception], action: Callable[[], object]) -> Exception:
    try:
        action()
    except expected_error as error:
        return error
    raise AssertionError(f"Expected {expected_error.__name__} to be raised.")
