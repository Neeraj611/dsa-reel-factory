"""Configuration, paths, model asset management, and system binary resolution."""

from __future__ import annotations

import os
import shutil
import urllib.request
from pathlib import Path
from typing import Optional

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
ASSETS_DIR = PROJECT_ROOT / "assets"
FONTS_DIR = ASSETS_DIR / "fonts"
SFX_DIR = ASSETS_DIR / "sound_effects"
OUTPUT_DIR = PROJECT_ROOT / "output"

# Video rendering specs (9:16 Instagram Reel)
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
VIDEO_FPS = 30
VIDEO_CODEC = "libx264"
AUDIO_CODEC = "aac"
AUDIO_SAMPLE_RATE = 24000

# Model URLs & filenames (100% open-source, no auth/billing required)
QWEN_GGUF_FILENAME = "qwen2.5-1.5b-instruct-q4_k_m.gguf"
QWEN_GGUF_URL = (
    "https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/"
    "qwen2.5-1.5b-instruct-q4_k_m.gguf"
)

KOKORO_ONNX_FILENAME = "kokoro-v1.0.onnx"
KOKORO_ONNX_URL = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
    "kokoro-v1.0.onnx"
)
KOKORO_VOICES_FILENAME = "voices-v1.0.bin"
KOKORO_VOICES_URL = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/"
    "voices-v1.0.bin"
)


def ensure_dirs() -> None:
    """Create required runtime directories if missing."""
    for d in (MODELS_DIR, FONTS_DIR, SFX_DIR, OUTPUT_DIR):
        d.mkdir(parents=True, exist_ok=True)


def download_file(url: str, dest: Path, chunk_size: int = 1024 * 1024) -> Path:
    """Stream-download a file atomically via a .part temp file."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest

    tmp_path = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "dsa-reel-factory/1.0"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(tmp_path, "wb") as f:
        while True:
            chunk = resp.read(chunk_size)
            if not chunk:
                break
            f.write(chunk)
    tmp_path.replace(dest)
    return dest


def get_qwen_model_path(auto_download: bool = True) -> Path:
    """Return path to Qwen2.5-1.5B-Instruct Q4_K_M GGUF, downloading if needed."""
    path = MODELS_DIR / QWEN_GGUF_FILENAME
    if not path.exists() and auto_download:
        download_file(QWEN_GGUF_URL, path)
    return path


def get_kokoro_paths(auto_download: bool = True) -> tuple[Path, Path]:
    """Return (onnx_path, voices_path) for Kokoro-82M ONNX."""
    onnx_path = MODELS_DIR / KOKORO_ONNX_FILENAME
    voices_path = MODELS_DIR / KOKORO_VOICES_FILENAME
    if auto_download:
        if not onnx_path.exists():
            download_file(KOKORO_ONNX_URL, onnx_path)
        if not voices_path.exists():
            download_file(KOKORO_VOICES_URL, voices_path)
    return onnx_path, voices_path


def get_ffmpeg_exe() -> str:
    """Resolve system ffmpeg or fall back to imageio-ffmpeg bundled binary."""
    system_ffmpeg = shutil.which("ffmpeg")
    if system_ffmpeg:
        return system_ffmpeg
    try:
        import imageio_ffmpeg

        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "FFmpeg binary not found on PATH and imageio-ffmpeg fallback unavailable."
        ) from exc


def get_ffprobe_exe() -> Optional[str]:
    """Resolve ffprobe if installed on PATH (optional; ffmpeg -i also probes)."""
    return shutil.which("ffprobe")


def resolve_font(kind: str = "sans") -> Optional[str]:
    """Find a clean sans or monospace TrueType font across Linux and Windows."""
    if kind == "mono":
        candidates = [
            str(FONTS_DIR / "JetBrainsMono-Regular.ttf"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
            "C:/Windows/Fonts/consolab.ttf",
            "C:/Windows/Fonts/consola.ttf",
        ]
    elif kind == "bold":
        candidates = [
            str(FONTS_DIR / "Inter-Bold.ttf"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
            "C:/Windows/Fonts/arialbd.ttf",
        ]
    else:
        candidates = [
            str(FONTS_DIR / "Inter-Regular.ttf"),
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
            "C:/Windows/Fonts/arial.ttf",
        ]

    for c in candidates:
        if os.path.exists(c):
            return c
    return None
