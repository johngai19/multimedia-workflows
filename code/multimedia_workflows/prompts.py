"""Prompt templates (Chapter 4): fixed, variable and style segments.

The fixed segment names the product, the variable segment carries the
per-item change, the style segment carries the brand look. Only the
variable segment changes between items in one batch.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class PromptTemplate:
    fixed: str
    variable: str
    style: str

    def render(self, variable: str) -> str:
        if not variable.strip():
            raise ValueError("variable segment must not be empty")
        return f"{self.fixed}, {variable}, {self.style}"

    def batch(self, variables):
        seen = set()
        out = []
        for v in variables:
            if v in seen:
                raise ValueError(f"duplicate variable segment: {v!r}")
            seen.add(v)
            out.append(self.render(v))
        return out
