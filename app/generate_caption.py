"""Instagram Reel caption generator."""

from __future__ import annotations

from pathlib import Path
from app.validate_script import ReelScript


def generate_caption(script: ReelScript, out_dir: Path) -> Path:
    """Write formatted Instagram Reel caption with complexity summary and hashtags."""
    out_dir.mkdir(parents=True, exist_ok=True)

    caption_body = script.instagram_caption.strip()
    if "#DSA" not in caption_body:
        caption_body += "\n\n#DSA #CodingInterview #Python #HinglishCoding #Algorithms #TechIndia"

    full_text = (
        f"{script.title}\n"
        f"{'=' * len(script.title)}\n\n"
        f"{caption_body}\n\n"
        f"Complexity Summary:\n"
        f"- Time: {script.complexity.time}\n"
        f"- Space: {script.complexity.space}\n"
    )
    caption_path = out_dir / "caption.txt"
    caption_path.write_text(full_text, encoding="utf-8")
    return caption_path
