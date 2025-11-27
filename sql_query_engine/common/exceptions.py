class EngineError(Exception):
    """Base engine error"""
    pass


class ValidationError(EngineError):
    pass


class MetadataError(EngineError):
    pass


class JoinPlannerError(EngineError):
    pass
