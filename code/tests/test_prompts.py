import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from multimedia_workflows.prompts import PromptTemplate


def test_render_joins_segments():
    t = PromptTemplate("ceramic teapot", "blue glaze", "studio light")
    assert t.render("red glaze") == "ceramic teapot, red glaze, studio light"


def test_empty_variable_rejected():
    t = PromptTemplate("a", "b", "c")
    try:
        t.render("  ")
    except ValueError:
        return
    raise AssertionError("empty variable accepted")


def test_batch_rejects_duplicates():
    t = PromptTemplate("a", "b", "c")
    try:
        t.batch(["x", "x"])
    except ValueError:
        return
    raise AssertionError("duplicate variable accepted")
