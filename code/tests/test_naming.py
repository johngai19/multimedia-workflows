from multimedia_workflows.naming import AssetName, slug


def test_filename():
    name = AssetName("shortline", "hero", "20261211", 3)
    assert name.filename("png") == "shortline-hero-20261211-0003.png"


def test_slug():
    assert slug("Short Video Line!") == "short-video-line"
