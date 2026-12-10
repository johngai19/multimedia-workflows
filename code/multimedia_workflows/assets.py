"""Asset register records (Chapter 21): seven fields, none
optional. A record with a missing field is incomplete and must not
enter a commercial delivery package.
"""
import hashlib
from dataclasses import dataclass

FIELDS = ("name", "kind", "version", "sha256", "source", "license",
          "used_in_chapters")


@dataclass(frozen=True)
class AssetRecord:
    name: str
    kind: str
    version: str
    sha256: str
    source: str
    license: str
    used_in_chapters: tuple

    def __post_init__(self):
        for f in FIELDS:
            if not getattr(self, f):
                raise ValueError(f"field {f} must not be empty")
        if len(self.sha256) != 64 or not all(
                c in "0123456789abcdef" for c in self.sha256.lower()):
            raise ValueError("sha256 must be 64 hex chars")

    def commercial_ok(self):
        return self.license.strip().lower() not in ("", "unknown", "unclear")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()
