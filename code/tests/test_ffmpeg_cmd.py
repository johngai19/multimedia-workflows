import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
from multimedia_workflows.ffmpeg_cmd import assemble_cmd, extract_audio_cmd


def test_assemble_cmd_has_loudnorm_and_faststart():
    cmd = assemble_cmd(["a.mp4", "b.mp4"], "mix.wav", "sub.srt", "out.mp4")
    joined = " ".join(cmd)
    assert "loudnorm" in joined and "I=-14" in joined
    assert "+faststart" in joined
    assert cmd[0] == "ffmpeg" and cmd[-1] == "out.mp4"


def test_assemble_cmd_requires_clips():
    try:
        assemble_cmd([], "mix.wav", "sub.srt", "out.mp4")
    except ValueError:
        return
    raise AssertionError("empty clip list accepted")


def test_extract_audio_cmd():
    cmd = extract_audio_cmd("film.mp4", "mix.wav")
    assert cmd[0] == "ffmpeg" and "-vn" in cmd and cmd[-1] == "mix.wav"
