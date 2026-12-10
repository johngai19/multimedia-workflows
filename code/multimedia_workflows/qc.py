"""Quality-control checklist (Chapter 19): defect catalogue ids
start at D001 and run consecutively; samples are drawn per the rule.
"""
from dataclasses import dataclass, field


@dataclass
class QCChecklist:
    items: list
    sample_rate: float = 0.1
    defects: dict = field(default_factory=dict)
    _next_defect: int = 1

    def __post_init__(self):
        if not 0 < self.sample_rate <= 1:
            raise ValueError("sample_rate must be in (0, 1]")

    def sample_count(self, batch_size):
        if batch_size < 0:
            raise ValueError("batch_size must not be negative")
        return max(1, round(batch_size * self.sample_rate)) if batch_size else 0

    def record_defect(self, item, note):
        if item not in self.items:
            raise ValueError(f"item not on checklist: {item!r}")
        did = f"D{self._next_defect:03d}"
        self._next_defect += 1
        self.defects[did] = {"item": item, "note": note}
        return did

    def passed(self):
        return not self.defects
