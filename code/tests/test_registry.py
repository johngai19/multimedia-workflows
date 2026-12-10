from multimedia_workflows.registry import Asset


def test_registry_validation():
    asset = Asset("txt2img-v1", "workflow", "1.0.0", "a" * 64, "Apache-2.0", [2, 4])
    assert asset.validate() == []
    bad = Asset("x", "lora", "1.0.0", "zz", "", [])
    assert len(bad.validate()) == 3
