"""LoRA stack (Chapters 7-8): model and clip strengths are
clamped to [0, 1]; the stack renders LoraLoader parameters.
"""
from dataclasses import dataclass, field


def _clamp(x):
    if not 0.0 <= x <= 1.0:
        raise ValueError(f"LoRA strength must be in [0, 1]: {x}")
    return x


@dataclass
class LoraStack:
    entries: list = field(default_factory=list)

    def add(self, name, model_strength, clip_strength=None):
        if clip_strength is None:
            clip_strength = model_strength
        self.entries.append((name, _clamp(model_strength),
                             _clamp(clip_strength)))
        return self

    def loader_params(self):
        return [{"lora": n, "model_strength": m, "clip_strength": c}
                for n, m, c in self.entries]

    def names(self):
        return [n for n, _, _ in self.entries]
