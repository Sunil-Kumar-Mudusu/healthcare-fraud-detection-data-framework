class HFDDFError(Exception):
    """Base exception for the Healthcare Fraud Detection Data Framework."""


class IngestionError(HFDDFError):
    """Raised when claims ingestion fails."""


class SchemaValidationError(HFDDFError):
    """Raised when schema validation cannot be executed."""


class ProfilingError(HFDDFError):
    """Raised when claims profiling fails."""


class FraudRuleError(HFDDFError):
    """Raised when the fraud rule engine encounters an unrecoverable error."""


class AnomalyDetectionError(HFDDFError):
    """Raised when anomaly detection fails."""


class RiskScoreError(HFDDFError):
    """Raised when risk score calculation fails."""


class AuditLoggerError(HFDDFError):
    """Raised when the audit logger cannot write an event."""


class LineageError(HFDDFError):
    """Raised when a lineage record cannot be written or read."""


class MetadataStoreError(HFDDFError):
    """Raised when the metadata store cannot persist or query data."""
