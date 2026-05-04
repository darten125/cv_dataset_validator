import argparse
import logging
import sys
from pathlib import Path

from domain.enums import Severity
from app.interfaces.report_writer import ReportWriter
from app.services.audit_service import AuditService
from app.services.finding_aggregator import FindingAggregator
from app.services.rule_registry import RuleRegistry
from app.use_cases.run_audit import RunAuditUseCase
from infrastructure.dataset.dataset_index_builder import DatasetIndexBuilder
from infrastructure.dataset.layout_detector import LayoutDetector
from infrastructure.dataset.path_resolver import PathResolver
from infrastructure.dataset.yaml_parser import YamlParser
from infrastructure.dataset.yolo_dataset_loader import YoloDatasetLoader
from infrastructure.imaging.image_hashing import ExactImageHasher
from infrastructure.imaging.pillow_image_reader import PillowImageReader
from infrastructure.logging.logger_factory import configure_logging
from infrastructure.reporting.csv_report_writer import CsvReportWriter
from infrastructure.reporting.html_report_writer import HtmlReportWriter
from infrastructure.reporting.json_report_writer import JsonReportWriter
from infrastructure.reporting.report_context_builder import ReportContextBuilder
from shared.exceptions import DatasetValidatorError

def build_use_case(report_formats: tuple[str, ...]) -> RunAuditUseCase:
    path_resolver = PathResolver()
    context_builder = ReportContextBuilder()
    writers = build_report_writers(report_formats, context_builder)

    dataset_loader = YoloDatasetLoader(
        layout_detector=LayoutDetector(),
        yaml_parser=YamlParser(),
        index_builder=DatasetIndexBuilder(path_resolver),
        image_reader=PillowImageReader(),
        image_hasher=ExactImageHasher(),
    )
    audit_service = AuditService(
        rule_registry=RuleRegistry(),
        finding_aggregator=FindingAggregator(),
    )
    return RunAuditUseCase(
        dataset_loader=dataset_loader,
        audit_service=audit_service,
        report_writers=writers,
    )


def build_report_writers(
    report_formats: tuple[str, ...],
    context_builder: ReportContextBuilder,
) -> list[ReportWriter]:
    available: dict[str, ReportWriter] = {
        "json": JsonReportWriter(context_builder),
        "csv": CsvReportWriter(context_builder),
        "html": HtmlReportWriter(context_builder),
    }
    return [available[report_format] for report_format in report_formats]


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Audit a local YOLO object detection dataset. "
            "Reports are written to outputs by default."
        ),
    )
    parser.add_argument("dataset_path", type=Path, help="Path to dataset root containing data.yaml.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Optional directory for generated reports. Defaults to outputs.",
    )
    parser.add_argument(
        "--reports",
        nargs="*",
        default=["json", "csv", "html"],
        choices=["json", "csv", "html"],
        help="Report formats to generate. Defaults to json csv html.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    configure_logging()
    args = parse_args(argv or sys.argv[1:])

    try:
        use_case = build_use_case(tuple(args.reports))
        result = use_case.execute(args.dataset_path, args.output_dir)
    except DatasetValidatorError as error:
        logging.getLogger(__name__).error("%s", error)
        return 1

    print_summary(result, use_case.last_response.report_paths)
    return 0


def print_summary(result, report_paths: list[Path]) -> None:
    summary = result.dataset_summary
    print("Dataset audit finished")
    print(f"Images: {summary.total_images}")
    print(f"Labels: {summary.total_labels}")
    print(f"Annotations: {summary.total_annotations}")
    print(f"Findings: {result.total_findings}")
    print(f"Critical findings: {result.findings_by_severity.get(Severity.CRITICAL, 0)}")

    if report_paths:
        print("Reports:")
        for path in report_paths:
            print(f"- {path}")


if __name__ == "__main__":
    raise SystemExit(main())
