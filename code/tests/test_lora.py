import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from multimedia_workflows.lora import LoraStack


def test_strength_defaults_clip_to_model():
    s = LoraStack().add("brand.safetensors", 0.8)
    assert s.loader_params() == [{"lora": "brand.safetensors",
                                  "model_strength": 0.8,
                                  "clip_strength": 0.8}]


def test_strength_out_of_range_rejected():
    try:
        LoraStack().add("x.safetensors", 1.5)
    except ValueError:
        return
    raise AssertionError("strength 1.5 accepted")
