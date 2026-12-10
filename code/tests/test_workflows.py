import sys, pathlib, json
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
WF = pathlib.Path(__file__).parent.parent / "workflows"


def test_all_workflow_jsons_parse_and_carry_chapter():
    files = sorted(WF.glob("*.json"))
    assert len(files) >= 25, f"only {len(files)} workflow files"
    for f in files:
        d = json.loads(f.read_text(encoding="utf-8"))
        assert "chapter" in d or "nodes" in d, f.name


def test_node_graph_links_reference_existing_nodes():
    for f in sorted(WF.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if "nodes" not in d:
            continue
        ids = {n["id"] for n in d["nodes"]}
        assert ids, f.name
        for link in d["links"]:
            assert link[1] in ids and link[3] in ids, (f.name, link)


def test_param_files_carry_kind_and_chapter():
    for f in sorted(WF.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if "nodes" in d:
            continue
        assert d.get("kind") and isinstance(d.get("chapter"), int), f.name
