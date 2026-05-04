from collections.abc import Sequence

from domain.rules.annotation_rule import AnnotationRule
from domain.rules.base_rule import BaseRule
from domain.rules.class_rule import ClassRule
from domain.rules.duplicate_rule import DuplicateRule
from domain.rules.integrity_rule import IntegrityRule
from domain.rules.split_rule import SplitRule
from domain.rules.statistics_rule import StatisticsRule

class RuleRegistry:
    def __init__(self, rules: Sequence[BaseRule] | None = None) -> None:
        self._rules = list(rules) if rules is not None else self._default_rules()

    def active_rules(self) -> list[BaseRule]:
        return list(self._rules)

    def _default_rules(self) -> list[BaseRule]:
        return [
            IntegrityRule(),
            AnnotationRule(),
            ClassRule(),
            SplitRule(),
            StatisticsRule(),
            DuplicateRule(),
        ]
