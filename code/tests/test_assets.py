import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from multimedia_workflows.assets import AssetRecord, sha256_file
import hashlib


def test_record_requires_all_seven_fields():
    try:
        AssetRecord("a", "model", "1.0", "0" * 64, "repo", "", (2,))
    except ValueError:
        return
    raise AssertionError("empty license accepted")


def test_bad_sha_rejected():
    try:
        AssetRecord("a", "model", "1.0", "xyz", "repo", "MIT", (2,))
    except ValueError:
        return
    raise AssertionError("bad sha accepted")


def test_commercial_ok_flags_unknown_license():
    r = AssetRecord("a", "model", "1.0", "a" * 64, "repo", "unknown", (2,))
    assert not r.commercial_ok()
    r2 = AssetRecord("a", "model", "1.0", "a" * 64, "repo", "Apache-2.0", (2,))
    assert r2.commercial_ok()


def test_sha256_file_matches_hashlib(tmp_path=None):
    import tempfile, os
    with tempfile.NamedTemporaryFile(delete=False) as fh:
        fh.write(b"hello")
        p = fh.name
    try:
        assert sha256_file(p) == hashlib.sha256(b"hello").hexdigest()
    finally:
        os.remove(p)
