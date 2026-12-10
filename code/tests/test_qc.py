import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from multimedia_workflows.qc import QCChecklist


def test_defect_ids_consecutive_from_d001():
    q = QCChecklist(["resolution", "framing"])
    assert q.record_defect("resolution", "blurry") == "D001"
    assert q.record_defect("framing", "tight crop") == "D002"
    assert not q.passed()


def test_sample_count_rounds_and_floors_at_one():
    q = QCChecklist(["resolution"], sample_rate=0.1)
    assert q.sample_count(100) == 10
    assert q.sample_count(3) == 1
    assert q.sample_count(0) == 0


def test_off_list_item_rejected():
    q = QCChecklist(["resolution"])
    try:
        q.record_defect("audio", "noisy")
    except ValueError:
        return
    raise AssertionError("off-list item accepted")
