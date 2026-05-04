from dataclasses import dataclass

@dataclass(slots=True)
class Annotation:
    class_id: int
    x_center: float
    y_center: float
    width: float
    height: float
    raw_line: str = ""
    line_number: int = 0


@dataclass(slots=True)
class AnnotationParseIssue:
    line_number: int
    raw_line: str
    message: str
    reason: str
