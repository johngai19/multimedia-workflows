"""ffmpeg command builders (Chapters 12, 15, 17). These build
argument lists only; nothing is executed here. Loudness target is
-14 LUFS (EBU R128 style delivery), video is h264 crf 18.
"""
LOUDNESS_LUFS = -14


def loudnorm_args():
    return ["loudnorm", f"I={LOUDNESS_LUFS}", "TP=-1.5", "LRA=11"]


def assemble_cmd(clips, audio, subtitles, out, width=1920, height=1080,
                 fps=30, crf=18):
    if not clips:
        raise ValueError("at least one clip is required")
    cmd = ["ffmpeg", "-y"]
    for c in clips:
        cmd += ["-i", c]
    cmd += ["-i", audio]
    cmd += ["-filter_complex",
            f"[0:v]scale={width}:{height},fps={fps}[v];"
            f"[1:a]{','.join(loudnorm_args())}[a]"]
    cmd += ["-map", "[v]", "-map", "[a]", "-vf",
            f"subtitles={subtitles}", "-c:v", "libx264", "-crf", str(crf),
            "-movflags", "+faststart", out]
    return cmd


def extract_audio_cmd(video, out, sample_rate=48000):
    return ["ffmpeg", "-y", "-i", video, "-vn", "-ar", str(sample_rate),
            "-ac", "2", out]
