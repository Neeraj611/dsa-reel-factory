"""End-to-end Two Sum Reel generation & MP4 verification test."""

from __future__ import annotations

from pathlib import Path
import pytest

from app.main import run_pipeline
from app.render_video import validate_mp4


def test_e2e_two_sum_reel_fast(tmp_path: Path):
    """Run full pipeline (blueprint + Kokoro TTS + Pillow/Matplotlib + FFmpeg) and validate MP4."""
    outputs = run_pipeline(
        prompt="Explain Two Sum using HashMap in simple Hinglish. Duration 25 seconds.",
        duration=25,
        out_dir=tmp_path,
        use_llm=False,  # Qwen LLM is tested in test_e2e_with_llm / live run
    )
    for key in ("mp4", "cover", "caption", "script", "srt", "ass", "voiceover", "log"):
        assert Path(outputs[key]).exists(), f"Missing deliverable: {key}"

    meta = validate_mp4(Path(outputs["mp4"]))
    assert meta.width == 1080
    assert meta.height == 1920
    assert abs(meta.fps - 30.0) < 0.5
    assert "h264" in meta.video_codec
    assert "aac" in meta.audio_codec
    assert 15.0 <= meta.duration_sec <= 40.0
