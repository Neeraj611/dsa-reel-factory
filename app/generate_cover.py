"""High-contrast 1080x1920 Reel cover image generator."""

from __future__ import annotations

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from app.config import VIDEO_HEIGHT, VIDEO_WIDTH, resolve_font
from app.validate_script import ReelScript


def _load_font(kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = resolve_font(kind)
    if path:
        return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def generate_cover_image(script: ReelScript, out_dir: Path, theme: str = "dark_neon") -> Path:
    """Render a crisp 1080x1920 vertical Instagram Reel cover PNG."""
    out_dir.mkdir(parents=True, exist_ok=True)
    bg_color = (12, 16, 28) if theme != "dracula" else (24, 24, 37)
    accent = (56, 189, 248) if theme == "dark_neon" else (167, 139, 250)
    green = (52, 211, 153)

    img = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), bg_color)
    draw = ImageDraw.Draw(img)

    # Subtle grid background
    for x in range(0, VIDEO_WIDTH, 72):
        draw.line([(x, 0), (x, VIDEO_HEIGHT)], fill=(22, 29, 48), width=1)
    for y in range(0, VIDEO_HEIGHT, 72):
        draw.line([(0, y), (VIDEO_WIDTH, y)], fill=(22, 29, 48), width=1)

    # Top accent glow bar
    f_badge = _load_font("bold", 30)
    badge_txt = "HINGLISH DSA"
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    bw = bb[2] - bb[0]
    draw.rounded_rectangle([(80, 180), (80 + bw + 64, 248)], radius=34, fill=(22, 48, 72), outline=accent, width=3)
    f_title = _load_font("bold", 84)
    f_sub = _load_font("sans", 40)
    f_mono = _load_font("mono", 36)
    f_pill = _load_font("bold", 36)

    draw.text((112, 197), badge_txt, font=f_badge, fill=accent)

    # Main Title wrapped cleanly
    words = script.title.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= 16:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    y = 320
    for ln in lines[:4]:
        draw.text((80, y), ln, font=f_title, fill=(248, 250, 252))
        y += 108

    # Preview Card
    card_top = y + 60
    draw.rounded_rectangle(
        [(80, card_top), (VIDEO_WIDTH - 80, card_top + 430)],
        radius=32,
        fill=(20, 27, 45),
        outline=(51, 65, 85),
        width=3,
    )
    draw.text((120, card_top + 45), "EXAMPLE TRACE", font=f_badge, fill=(148, 163, 184))
    draw.text((120, card_top + 115), script.sample_input or "Step-by-step visualization", font=f_mono, fill=(226, 232, 240))
    draw.text((120, card_top + 205), f"Output => {script.sample_output or 'Verified'}", font=f_mono, fill=green)

    # Complexity pills inside card
    draw.rounded_rectangle(
        [(120, card_top + 295), (500, card_top + 375)],
        radius=20,
        fill=(16, 62, 54),
        outline=green,
        width=2,
    )
    draw.text((148, card_top + 314), f"Time: {script.complexity.time}", font=f_pill, fill=green)

    draw.rounded_rectangle(
        [(540, card_top + 295), (950, card_top + 375)],
        radius=20,
        fill=(26, 46, 84),
        outline=accent,
        width=2,
    )
    draw.text((568, card_top + 314), f"Space: {script.complexity.space}", font=f_pill, fill=accent)

    # Bottom footer
    draw.text((80, VIDEO_HEIGHT - 250), "Visual Dry Run + Python Code", font=f_sub, fill=(203, 213, 225))
    draw.text((80, VIDEO_HEIGHT - 185), "Swipe / Watch till end for O(n) trick", font=f_sub, fill=accent)

    cover_path = out_dir / "cover.png"
    img.save(str(cover_path), format="PNG")
    return cover_path
