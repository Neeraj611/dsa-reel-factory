"""Shared dark-mode visual primitives, syntax highlighting, easing, and Matplotlib charts."""

from __future__ import annotations

import io
import math
import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable

os.environ.setdefault(
    "MPLCONFIGDIR",
    str(Path(__file__).resolve().parent.parent / ".cache" / "matplotlib"),
)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from app.config import VIDEO_HEIGHT, VIDEO_WIDTH, resolve_font


@dataclass(frozen=True)
class ThemePalette:
    bg: tuple[int, int, int]
    grid: tuple[int, int, int]
    card_bg: tuple[int, int, int]
    card_border: tuple[int, int, int]
    code_bg: tuple[int, int, int]
    text: tuple[int, int, int]
    muted: tuple[int, int, int]
    accent: tuple[int, int, int]
    accent_dim: tuple[int, int, int]
    success: tuple[int, int, int]
    warn: tuple[int, int, int]
    danger: tuple[int, int, int]


THEMES: dict[str, ThemePalette] = {
    "dark_neon": ThemePalette(
        bg=(11, 15, 25),
        grid=(21, 28, 45),
        card_bg=(17, 24, 39),
        card_border=(51, 65, 85),
        code_bg=(13, 19, 33),
        text=(248, 250, 252),
        muted=(148, 163, 184),
        accent=(56, 189, 248),
        accent_dim=(22, 48, 72),
        success=(52, 211, 153),
        warn=(251, 191, 36),
        danger=(248, 113, 113),
    ),
    "midnight_code": ThemePalette(
        bg=(10, 12, 20),
        grid=(20, 24, 38),
        card_bg=(18, 22, 36),
        card_border=(63, 72, 102),
        code_bg=(12, 15, 26),
        text=(241, 245, 249),
        muted=(156, 163, 175),
        accent=(129, 140, 248),
        accent_dim=(38, 42, 82),
        success=(74, 222, 128),
        warn=(250, 204, 21),
        danger=(248, 113, 113),
    ),
    "dracula": ThemePalette(
        bg=(24, 25, 38),
        grid=(36, 38, 56),
        card_bg=(32, 34, 50),
        card_border=(68, 71, 90),
        code_bg=(26, 27, 40),
        text=(248, 248, 242),
        muted=(162, 170, 204),
        accent=(189, 147, 249),
        accent_dim=(58, 44, 88),
        success=(80, 250, 123),
        warn=(241, 250, 140),
        danger=(255, 85, 85),
    ),
}


def get_theme(name: str) -> ThemePalette:
    return THEMES.get(name, THEMES["dark_neon"])


@lru_cache(maxsize=32)
def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = resolve_font(kind)
    if path:
        return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * max(0.0, min(1.0, t))


def create_base_canvas(
    theme: ThemePalette,
    topic_title: str,
    scene_heading: str,
    global_progress: float,
    scene_idx: int,
    total_scenes: int,
) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create the 1080x1920 vertical frame with grid, progress bar, header, and main card."""
    img = Image.new("RGB", (VIDEO_WIDTH, VIDEO_HEIGHT), theme.bg)
    draw = ImageDraw.Draw(img)

    # Subtle technical grid
    for x in range(0, VIDEO_WIDTH, 72):
        draw.line([(x, 0), (x, VIDEO_HEIGHT)], fill=theme.grid, width=1)
    for y in range(0, VIDEO_HEIGHT, 72):
        draw.line([(0, y), (VIDEO_WIDTH, y)], fill=theme.grid, width=1)

    # Top segmented progress bar (safe zone y=78)
    bar_x0, bar_x1 = 56, VIDEO_WIDTH - 56
    bar_w = bar_x1 - bar_x0
    draw.rounded_rectangle([(bar_x0, 74), (bar_x1, 86)], radius=6, fill=theme.card_border)
    fill_x = bar_x0 + int(bar_w * max(0.02, min(1.0, global_progress)))
    draw.rounded_rectangle([(bar_x0, 74), (fill_x, 86)], radius=6, fill=theme.accent)

    # Top brand + topic badge
    f_badge = get_font("bold", 25)
    f_step = get_font("mono", 25)
    badge_txt = "HINGLISH DSA"
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    draw.rounded_rectangle(
        [(56, 108), (56 + (bb[2] - bb[0]) + 48, 154)],
        radius=22,
        fill=theme.accent_dim,
        outline=theme.accent,
        width=2,
    )
    draw.text((80, 117), badge_txt, font=f_badge, fill=theme.accent)
    draw.text((VIDEO_WIDTH - 210, 117), f"STEP {scene_idx + 1}/{total_scenes}", font=f_step, fill=theme.muted)

    # Scene Heading Banner (auto-fit width to stay inside 968px safe margin)
    heading = scene_heading.strip()
    head_size = 48
    f_head = get_font("bold", head_size)
    while head_size > 30 and draw.textbbox((0, 0), heading, font=f_head)[2] > (VIDEO_WIDTH - 112):
        head_size -= 4
        f_head = get_font("bold", head_size)
    draw.text((56, 182), heading, font=f_head, fill=theme.text)
    f_sub = get_font("sans", 28)
    draw.text((56, 246), topic_title, font=f_sub, fill=theme.muted)
    draw.line([(56, 294), (240, 294)], fill=theme.accent, width=4)

    # Main Animation Card (y=320..1020)
    draw.rounded_rectangle(
        [(56, 320), (VIDEO_WIDTH - 56, 1020)],
        radius=28,
        fill=theme.card_bg,
        outline=theme.card_border,
        width=3,
    )
    return img, draw


PY_KEYWORDS = {
    "def", "return", "for", "in", "if", "else", "elif", "while",
    "break", "and", "or", "not", "None", "True", "False", "class",
}


def draw_code_panel(
    draw: ImageDraw.ImageDraw,
    theme: ThemePalette,
    code: str,
    highlight_lines: Iterable[int],
    top: int = 1046,
    bottom: int = 1480,
) -> None:
    """Render a syntax-colored macOS-style Python code panel with active line highlights."""
    hl_set = set(highlight_lines)
    draw.rounded_rectangle(
        [(56, top), (VIDEO_WIDTH - 56, bottom)],
        radius=24,
        fill=theme.code_bg,
        outline=theme.card_border,
        width=2,
    )

    # Window traffic dots + header label
    for idx, col in enumerate([(248, 113, 113), (251, 191, 36), (52, 211, 153)]):
        cx = 92 + idx * 24
        cy = top + 26
        draw.ellipse([(cx - 7, cy - 7), (cx + 7, cy + 7)], fill=col)
    f_hdr = get_font("mono", 22)
    draw.text((180, top + 14), "solution.py", font=f_hdr, fill=theme.muted)
    draw.line([(56, top + 48), (VIDEO_WIDTH - 56, top + 48)], fill=theme.card_border, width=1)

    lines = code.splitlines()
    max_lines = 11
    if len(lines) > max_lines:
        # Center window around highlighted lines if long
        anchor = min(hl_set) - 1 if hl_set else 0
        start = max(0, min(len(lines) - max_lines, anchor - 3))
        visible = list(enumerate(lines[start : start + max_lines], start=start + 1))
    else:
        visible = list(enumerate(lines, start=1))

    f_code = get_font("mono", 26)
    y = top + 62
    line_h = 34
    for line_no, line_txt in visible:
        if y + line_h > bottom - 12:
            break
        if line_no in hl_set:
            draw.rounded_rectangle(
                [(68, y - 3), (VIDEO_WIDTH - 68, y + line_h - 4)],
                radius=8,
                fill=theme.accent_dim,
            )
            draw.rectangle([(68, y - 3), (75, y + line_h - 4)], fill=theme.accent)

        # Line number
        draw.text((86, y), f"{line_no:2d}", font=f_code, fill=(100, 116, 139))

        # Simple token-level syntax coloring
        x = 136
        tokens = re.findall(r"\s+|#.*|\".*?\"|'.*?'|[A-Za-z_]\w*|[0-9]+|[^\s\w]", line_txt)
        for tok in tokens:
            if tok.isspace():
                x += len(tok) * 15
                continue
            if tok.startswith("#"):
                col = (100, 116, 139)
            elif tok.startswith(('"', "'")):
                col = theme.success
            elif tok in PY_KEYWORDS:
                col = (192, 132, 252)
            elif tok.isdigit():
                col = theme.warn
            elif tok in {"(", ")", "[", "]", "{", "}", ":", "=", "+", "-", "<", ">"}:
                col = theme.accent
            else:
                col = theme.text
            draw.text((x, y), tok, font=f_code, fill=col)
            bbox = draw.textbbox((x, y), tok, font=f_code)
            x = bbox[2]
        y += line_h


def draw_complexity_footer(
    draw: ImageDraw.ImageDraw,
    theme: ThemePalette,
    time_str: str,
    space_str: str,
    emphasize: bool = False,
) -> None:
    """Draw Time and Space complexity badges at the bottom safe margin."""
    f_pill = get_font("bold", 28)
    y0, y1 = 1756, 1824
    w_time = 2 if not emphasize else 4

    draw.rounded_rectangle([(56, y0), (520, y1)], radius=18, fill=(16, 52, 46), outline=theme.success, width=w_time)
    draw.text((84, y0 + 17), f"Time: {time_str}", font=f_pill, fill=theme.success)

    draw.rounded_rectangle([(560, y0), (VIDEO_WIDTH - 56, y1)], radius=18, fill=theme.accent_dim, outline=theme.accent, width=w_time)
    draw.text((588, y0 + 17), f"Space: {space_str}", font=f_pill, fill=theme.accent)


def draw_subtitle_overlay(
    draw: ImageDraw.ImageDraw,
    theme: ThemePalette,
    words: list[str],
    active_word_idx: int,
) -> None:
    """Render high-contrast burned-in subtitle pill with active word highlight."""
    if not words:
        return
    f_sub = get_font("bold", 42)
    full_line = " ".join(words)
    # Compute centered layout
    total_bbox = draw.textbbox((0, 0), full_line, font=f_sub)
    text_w = total_bbox[2] - total_bbox[0]
    text_h = total_bbox[3] - total_bbox[1]

    # Wrap to 2 lines if wide
    if text_w > 880 and len(words) > 2:
        mid = len(words) // 2
        lines = [words[:mid], words[mid:]]
    else:
        lines = [words]

    box_w = min(960, max(360, text_w + 80)) if len(lines) == 1 else 920
    box_h = 92 if len(lines) == 1 else 150
    cx = VIDEO_WIDTH // 2
    cy = 1605
    draw.rounded_rectangle(
        [(cx - box_w // 2, cy - box_h // 2), (cx + box_w // 2, cy + box_h // 2)],
        radius=26,
        fill=(9, 13, 24),
        outline=theme.accent,
        width=2,
    )

    word_cursor = 0
    y_start = cy - (box_h // 2) + (22 if len(lines) == 1 else 20)
    for row_words in lines:
        row_str = " ".join(row_words)
        rb = draw.textbbox((0, 0), row_str, font=f_sub)
        rw = rb[2] - rb[0]
        x = cx - rw // 2
        for w in row_words:
            col = theme.warn if word_cursor == active_word_idx else theme.text
            draw.text((x, y_start), w, font=f_sub, fill=col)
            wb = draw.textbbox((x, y_start), w + " ", font=f_sub)
            x = wb[2]
            word_cursor += 1
        y_start += text_h + 18


@lru_cache(maxsize=8)
def render_complexity_chart(highlight_label: str, theme_name: str = "dark_neon") -> Image.Image:
    """Render a crisp dark-mode Big-O growth comparison chart using Matplotlib."""
    theme = get_theme(theme_name)
    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=100)
    bg_hex = "#{:02x}{:02x}{:02x}".format(*theme.card_bg)
    fig.patch.set_facecolor(bg_hex)
    ax.set_facecolor(bg_hex)

    n = np.linspace(1, 30, 80)
    curves = [
        ("O(1)", np.ones_like(n), "#38BDF8"),
        ("O(log n)", np.log2(n) * 3.0, "#34D399"),
        ("O(n)", n * 1.1, "#FBBF24"),
        ("O(n^2)", (n ** 2) * 0.08, "#F87171"),
    ]
    hl_clean = highlight_label.replace(" ", "").lower()

    for label, y, color in curves:
        is_hl = label.replace(" ", "").lower() == hl_clean
        ax.plot(
            n,
            y,
            label=label,
            color=color,
            linewidth=4.2 if is_hl else 1.8,
            alpha=1.0 if is_hl else 0.42,
        )

    ax.set_ylim(0, 38)
    ax.set_xlim(1, 30)
    ax.set_title("Time Complexity Scaling (Input Size n vs Operations)", color="#F8FAFC", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Input Size (n)", color="#94A3B8", fontsize=11)
    ax.set_ylabel("Operations", color="#94A3B8", fontsize=11)
    ax.tick_params(colors="#94A3B8", labelsize=10)
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.grid(color="#1E293B", linestyle="--", linewidth=0.8)
    leg = ax.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#334155", fontsize=11)
    for txt in leg.get_texts():
        txt.set_color("#F8FAFC")

    buf = io.BytesIO()
    plt.tight_layout()
    fig.savefig(buf, format="png", facecolor=bg_hex)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")
