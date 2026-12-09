"""FFmpeg video rendering and MP4 quality assurance validation."""

from __future__ import annotations

import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

from app.config import VIDEO_FPS, VIDEO_HEIGHT, VIDEO_WIDTH, get_ffmpeg_exe
from app.generate_subtitles import SubtitleCue
from app.generate_visuals import iter_reel_frames
from app.generate_voice import VoiceoverResult
from app.validate_script import ReelScript


@dataclass(frozen=True)
class VideoMetadata:
    path: Path
    size_bytes: int
    width: int
    height: int
    fps: float
    video_codec: str
    audio_codec: str
    duration_sec: float


def render_mp4(
    script: ReelScript,
    voice_result: VoiceoverResult,
    cues: list[SubtitleCue],
    out_dir: Path,
    theme_name: str = "dark_neon",
) -> VideoMetadata:
    """Pipe RGB24 frames and mux voiceover WAV into a 1080x1920 30fps H.264/AAC MP4."""
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4_path = out_dir / "reel.mp4"
    ffmpeg = get_ffmpeg_exe()

    cmd = [
        ffmpeg,
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{VIDEO_WIDTH}x{VIDEO_HEIGHT}",
        "-r",
        str(VIDEO_FPS),
        "-i",
        "-",
        "-i",
        str(voice_result.full_wav_path),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        "-shortest",
        str(mp4_path),
    ]

    proc = subprocess.Popen(
        cmd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert proc.stdin is not None
    try:
        for frame_bytes in iter_reel_frames(
            script=script,
            scene_timings=voice_result.scene_timings,
            cues=cues,
            theme_name=theme_name,
            fps=VIDEO_FPS,
        ):
            proc.stdin.write(frame_bytes)
        proc.stdin.close()
    except BrokenPipeError:
        pass

    _, stderr_bytes = proc.communicate(timeout=300)
    if proc.returncode != 0:
        err_msg = stderr_bytes.decode("utf-8", errors="replace")[-2000:]
        raise RuntimeError(f"FFmpeg exited with code {proc.returncode}:\n{err_msg}")

    return validate_mp4(
        mp4_path,
        expected_duration_sec=voice_result.total_duration_sec,
    )


def validate_mp4(
    mp4_path: Path,
    expected_duration_sec: float | None = None,
) -> VideoMetadata:
    """Inspect rendered MP4 via FFmpeg and assert resolution, aspect ratio, codecs, and audio."""
    if not mp4_path.exists():
        raise FileNotFoundError(f"Rendered MP4 missing: {mp4_path}")
    size_bytes = mp4_path.stat().st_size
    if size_bytes < 50_000:
        raise ValueError(f"Rendered MP4 suspiciously small ({size_bytes} bytes).")

    ffmpeg = get_ffmpeg_exe()
    proc = subprocess.run(
        [ffmpeg, "-i", str(mp4_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    info = proc.stderr

    dur_m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", info)
    if not dur_m:
        raise RuntimeError(f"Could not parse Duration from ffmpeg output:\n{info}")
    duration_sec = int(dur_m.group(1)) * 3600 + int(dur_m.group(2)) * 60 + float(dur_m.group(3))

    vid_m = re.search(r"Video:\s*([a-zA-Z0-9_]+).*?,\s*(\d+)x(\d+).*?,\s*(\d+(?:\.\d+)?)\s*fps", info)
    if not vid_m:
        raise RuntimeError(f"Could not parse Video stream from ffmpeg output:\n{info}")
    v_codec = vid_m.group(1).lower()
    width = int(vid_m.group(2))
    height = int(vid_m.group(3))
    fps = float(vid_m.group(4))

    aud_m = re.search(r"Audio:\s*([a-zA-Z0-9_]+)", info)
    if not aud_m:
        raise RuntimeError(f"No Audio stream found in {mp4_path}:\n{info}")
    a_codec = aud_m.group(1).lower()

    if (width, height) != (VIDEO_WIDTH, VIDEO_HEIGHT):
        raise ValueError(f"Invalid resolution {width}x{height}; expected {VIDEO_WIDTH}x{VIDEO_HEIGHT}.")
    if abs((width / height) - (9 / 16)) > 1e-3:
        raise ValueError(f"Invalid aspect ratio {width}:{height}; expected 9:16.")
    if "h264" not in v_codec:
        raise ValueError(f"Expected H.264 video codec, got {v_codec!r}.")
    if "aac" not in a_codec:
        raise ValueError(f"Expected AAC audio codec, got {a_codec!r}.")
    if duration_sec < 10.0:
        raise ValueError(f"Video duration too short: {duration_sec:.2f}s.")
    if expected_duration_sec is not None and abs(duration_sec - expected_duration_sec) > 0.6:
        raise ValueError(
            f"Video duration {duration_sec:.2f}s drifted from audio {expected_duration_sec:.2f}s."
        )

    return VideoMetadata(
        path=mp4_path,
        size_bytes=size_bytes,
        width=width,
        height=height,
        fps=fps,
        video_codec=v_codec,
        audio_codec=a_codec,
        duration_sec=duration_sec,
    )
