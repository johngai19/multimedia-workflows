"""File and asset naming rules (Chapter 1). Names are deterministic,
lowercase, hyphen-separated, with a date stamp and a zero-padded sequence.
"""
import re
from dataclasses import dataclass

_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


@dataclass(frozen=True)
class AssetName:
    project: str
    kind: str
    date: str  # YYYYMMDD
    seq: int

    def filename(self, ext: str) -> str:
        for part in (self.project, self.kind):
            if not _NAME_RE.match(part):
                raise ValueError(f"invalid name part: {part!r}")
        if not re.match(r"^\d{8}$", self.date):
            raise ValueError(f"date must be YYYYMMDD: {self.date!r}")
        return f"{self.project}-{self.kind}-{self.date}-{self.seq:04d}.{ext.lstrip('.')}"


def slug(text: str) -> str:
    out = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    if not out:
        raise ValueError("slug would be empty")
    return out
