"""Walk a directory tree and classify every symlink found."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, List

STATUS_OK = "ok"
STATUS_ABSOLUTE = "absolute"
STATUS_BROKEN = "broken"

HIDDEN_PREFIX = "."


@dataclass(frozen=True)
class LinkRecord:
    """One symlink discovered during the walk."""

    path: str
    target: str
    status: str
    depth: int

    @property
    def is_broken(self) -> bool:
        return self.status == STATUS_BROKEN

    def as_dict(self) -> dict:
        return {
            "path": self.path,
            "target": self.target,
            "status": self.status,
            "depth": self.depth,
        }


@dataclass
class AuditReport:
    """Collection of records plus the counts the CLI prints."""

    root: str
    links: List[LinkRecord] = field(default_factory=list)

    def add(self, record: LinkRecord) -> None:
        self.links.append(record)

    def summary(self) -> dict:
        counts = {STATUS_OK: 0, STATUS_ABSOLUTE: 0, STATUS_BROKEN: 0}
        for record in self.links:
            counts[record.status] = counts.get(record.status, 0) + 1
        return counts

    def broken(self) -> List[LinkRecord]:
        return [record for record in self.links if record.is_broken]

    def as_dict(self) -> dict:
        return {
            "root": self.root,
            "summary": self.summary(),
            "links": [record.as_dict() for record in self.links],
        }


def classify(path: Path, target: str) -> str:
    """Pick a status for a link; broken takes precedence over absolute."""
    if not os.path.exists(path):
        return STATUS_BROKEN
    if os.path.isabs(target):
        return STATUS_ABSOLUTE
    return STATUS_OK


def iter_links(root: Path, skip_hidden: bool = False) -> Iterator[LinkRecord]:
    """Yield a record per symlink under root without following links."""
    root = Path(root).resolve()
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        current_path = Path(current)
        depth = len(current_path.relative_to(root).parts)
        if skip_hidden:
            dirnames[:] = [name for name in dirnames if not name.startswith(HIDDEN_PREFIX)]
        for name in list(dirnames) + list(filenames):
            candidate = current_path / name
            if not candidate.is_symlink():
                continue
            target = os.readlink(candidate)
            yield LinkRecord(
                path=str(candidate),
                target=target,
                status=classify(candidate, target),
                depth=depth,
            )


def audit(root: Path, skip_hidden: bool = False) -> AuditReport:
    """Scan root and return a sorted report of every symlink found."""
    report = AuditReport(root=str(Path(root).resolve()))
    for record in sorted(iter_links(root, skip_hidden), key=lambda item: item.path):
        report.add(record)
    return report
