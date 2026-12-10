"""Asset registry (Chapter 21). One record per workflow, model or LoRA:
name, kind, version, sha256, source, licence, and the chapters that use it.
"""
import hashlib
from dataclasses import dataclass, field


@dataclass
class Asset:
    name: str
    kind: str  # workflow | checkpoint | lora | controlnet | voice
    version: str
    sha256: str
    licence: str
    chapters: list[int] = field(default_factory=list)

    def validate(self) -> list[str]:
        problems = []
        if len(self.sha256) != 64 or not all(c in "0123456789abcdef" for c in self.sha256):
            problems.append("sha256 must be 64 lowercase hex characters")
        if not self.licence:
            problems.append("licence is required before commercial use")
        if not self.chapters:
            problems.append("at least one using chapter is required")
        return problems


def sha256_file(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()
