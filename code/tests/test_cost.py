import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from multimedia_workflows.cost import CostRecord


def test_levels_recorded_separately():
    r = CostRecord()
    r.add("per_image", "hero", 0.5, "USD", "20261211")
    r.add("per_film", "film", 12.0, "USD", "20261211")
    assert r.total("per_image") == 0.5
    assert r.total("per_film") == 12.0
    assert r.total("per_minute") == 0


def test_unknown_level_rejected():
    r = CostRecord()
    try:
        r.add("per_second", "x", 1.0, "USD", "20261211")
    except ValueError:
        return
    raise AssertionError("unknown level accepted")


def test_negative_amount_rejected():
    r = CostRecord()
    try:
        r.add("per_image", "x", -1.0, "USD", "20261211")
    except ValueError:
        return
    raise AssertionError("negative amount accepted")
