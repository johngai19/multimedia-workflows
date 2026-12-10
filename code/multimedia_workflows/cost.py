"""Three-level cost records (Chapter 20): per image, per minute,
per film. Levels are recorded separately and never mixed in one sum.
"""
from dataclasses import dataclass, field


LEVELS = ("per_image", "per_minute", "per_film")


@dataclass
class CostRecord:
    entries: dict = field(default_factory=lambda: {lv: [] for lv in LEVELS})

    def add(self, level, task, amount, unit, date):
        if level not in LEVELS:
            raise ValueError(f"unknown level: {level!r}")
        if amount < 0:
            raise ValueError("amount must not be negative")
        self.entries[level].append(
            {"task": task, "amount": amount, "unit": unit, "date": date})

    def total(self, level):
        if level not in LEVELS:
            raise ValueError(f"unknown level: {level!r}")
        return round(sum(e["amount"] for e in self.entries[level]), 4)

    def summary(self):
        return {lv: self.total(lv) for lv in LEVELS}
