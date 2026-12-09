"""Procedural royalty-free sound effects generator using NumPy + soundfile."""

from __future__ import annotations

from pathlib import Path
import numpy as np
import soundfile as sf

from app.config import AUDIO_SAMPLE_RATE, SFX_DIR


def _write_wav(path: Path, samples: np.ndarray, sr: int = AUDIO_SAMPLE_RATE) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(samples, -0.95, 0.95).astype(np.float32)
    sf.write(str(path), clipped, sr)
    return path


def ensure_sfx_assets(sr: int = AUDIO_SAMPLE_RATE) -> dict[str, Path]:
    """Generate clean UI transition sound effects if missing and return paths."""
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)

    paths: dict[str, Path] = {}

    # 1. Soft scene-transition whoosh (0.28s filtered noise sweep)
    whoosh_path = SFX_DIR / "whoosh.wav"
    if not whoosh_path.exists():
        n = int(0.28 * sr)
        t = np.linspace(0, 0.28, n, endpoint=False)
        noise = rng.normal(0.0, 1.0, n)
        # Moving-average low-pass smoothing + bell envelope
        kernel = np.ones(24) / 24.0
        smooth = np.convolve(noise, kernel, mode="same")
        env = np.sin(np.pi * t / 0.28) ** 1.8
        tone = 0.25 * np.sin(2 * np.pi * (180 + 420 * (t / 0.28)) * t)
        _write_wav(whoosh_path, 0.22 * (smooth * 0.75 + tone) * env, sr)
    paths["whoosh"] = whoosh_path

    # 2. Crisp UI pop (0.09s pitch-drop sine)
    pop_path = SFX_DIR / "pop.wav"
    if not pop_path.exists():
        n = int(0.09 * sr)
        t = np.linspace(0, 0.09, n, endpoint=False)
        freq = 680.0 * np.exp(-18.0 * t) + 180.0
        phase = 2 * np.pi * np.cumsum(freq) / sr
        env = np.exp(-32.0 * t) * (1.0 - np.exp(-400.0 * t))
        _write_wav(pop_path, 0.28 * np.sin(phase) * env, sr)
    paths["pop"] = pop_path

    # 3. Success chime (0.42s major triad arpeggio)
    chime_path = SFX_DIR / "chime.wav"
    if not chime_path.exists():
        n = int(0.42 * sr)
        t = np.linspace(0, 0.42, n, endpoint=False)
        sig = np.zeros(n, dtype=np.float32)
        for offset, freq in [(0.0, 523.25), (0.06, 659.25), (0.12, 783.99)]:
            mask = t >= offset
            dt = t[mask] - offset
            env = np.exp(-8.5 * dt) * np.minimum(1.0, dt / 0.008)
            sig[mask] += 0.16 * np.sin(2 * np.pi * freq * dt) * env
        _write_wav(chime_path, sig, sr)
    paths["chime"] = chime_path

    return paths
