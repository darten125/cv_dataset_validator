from domain.enums import FindingType, RecommendedAction, Severity

class ActionPolicy:
    _TYPE_ACTIONS: dict[FindingType, RecommendedAction] = {
        FindingType.MISSING_IMAGE: RecommendedAction.REVIEW,
        FindingType.MISSING_LABEL: RecommendedAction.FIX,
        FindingType.CORRUPTED_IMAGE: RecommendedAction.REMOVE,
        FindingType.UNSUPPORTED_IMAGE_FORMAT: RecommendedAction.FIX,
        FindingType.UNREADABLE_ANNOTATION: RecommendedAction.FIX,
        FindingType.EMPTY_ANNOTATION: RecommendedAction.REVIEW,
        FindingType.EMPTY_ANNOTATION_LINE: RecommendedAction.FIX,
        FindingType.INVALID_ANNOTATION_LINE: RecommendedAction.FIX,
        FindingType.INVALID_CLASS_ID: RecommendedAction.FIX,
        FindingType.BBOX_OUT_OF_BOUNDS: RecommendedAction.FIX,
        FindingType.INVALID_BBOX_DIMENSIONS: RecommendedAction.FIX,
        FindingType.SPLIT_INCONSISTENCY: RecommendedAction.REVIEW,
        FindingType.DATASET_STATISTICS_WARNING: RecommendedAction.REVIEW,
        FindingType.DUPLICATE_ITEM: RecommendedAction.REVIEW,
    }

    def recommend(
        self,
        finding_type: FindingType,
        severity: Severity,
    ) -> RecommendedAction:
        if severity == Severity.INFO:
            return RecommendedAction.IGNORE
        return self._TYPE_ACTIONS.get(finding_type, RecommendedAction.REVIEW)
