"""linkaudit: find broken and absolute symlinks under a root."""

from linkaudit.audit import (
    STATUS_ABSOLUTE,
    STATUS_BROKEN,
    STATUS_OK,
    AuditReport,
    LinkRecord,
    audit,
)

__all__ = [
    "STATUS_ABSOLUTE",
    "STATUS_BROKEN",
    "STATUS_OK",
    "AuditReport",
    "LinkRecord",
    "audit",
]

__version__ = "0.2.0"
