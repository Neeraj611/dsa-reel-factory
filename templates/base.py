"""Studio-grade 2x anti-aliased motion graphics, atmospheric backgrounds, and Matplotlib charts."""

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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from app.config import VIDEO_HEIGHT, VIDEO_WIDTH, resolve_font

CARD_X0, CARD_Y0 = 52, 314
CARD_X1, CARD_Y1 = VIDEO_WIDTH - 52, 1026
CARD_W = CARD_X1 - CARD_X0  # 976
CARD_H = CARD_Y1 - CARD_Y0  # 712


@dataclass(frozen=True)
class ThemePalette:
    bg: tuple[int, int, int]
    glow: tuple[int, int, int]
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
        bg=(7, 10, 19),
        glow=(16, 48, 86),
        card_bg=(14, 21, 36),
        card_border=(56, 75, 106),
        code_bg=(11, 16, 29),
        text=(248, 250, 252),
        muted=(148, 163, 184),
        accent=(56, 189, 248),
        accent_dim=(20, 52, 84),
        success=(52, 211, 153),
        warn=(251, 191, 36),
        danger=(248, 113, 113),
    ),
    "midnight_code": ThemePalette(
        bg=(7, 9, 17),
        glow=(34, 38, 88),
        card_bg=(15, 19, 34),
        card_border=(72, 82, 122),
        code_bg=(10, 13, 25),
        text=(241, 245, 249),
        muted=(156, 163, 175),
        accent=(129, 140, 248),
        accent_dim=(38, 42, 88),
        success=(74, 222, 128),
        warn=(250, 204, 21),
        danger=(248, 113, 113),
    ),
    "dracula": ThemePalette(
        bg=(18, 19, 30),
        glow=(54, 38, 84),
        card_bg=(28, 30, 46),
        card_border=(78, 82, 110),
        code_bg=(21, 22, 34),
        text=(248, 248, 242),
        muted=(166, 174, 208),
        accent=(189, 147, 249),
        accent_dim=(58, 44, 92),
        success=(80, 250, 123),
        warn=(241, 250, 140),
        danger=(255, 85, 85),
    ),
}


def get_theme(name: str) -> ThemePalette:
    return THEMES.get(name, THEMES["dark_neon"])


@lru_cache(maxsize=48)
def get_font(kind: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = resolve_font(kind)
    if path:
        return ImageFont.truetype(path, size=size)
    return ImageFont.load_default()


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * max(0.0, min(1.0, t))


@lru_cache(maxsize=4)
def _cached_backdrop(theme_name: str) -> Image.Image:
    """Pre-render radial spotlight, dot-matrix, and soft card shadows once per theme."""
    theme = get_theme(theme_name)
    yy, xx = np.mgrid[0:VIDEO_HEIGHT, 0:VIDEO_WIDTH].astype(np.float32)

    # Dual radial glow: primary spotlight behind DSA card + subtle bottom accent aura
    dx1 = (xx - VIDEO_WIDTH * 0.5) / (VIDEO_WIDTH * 0.65)
    dy1 = (yy - 660.0) / 560.0
    g1 = np.exp(-(dx1 * dx1 + dy1 * dy1) * 1.45)

    dx2 = (xx - VIDEO_WIDTH * 0.5) / (VIDEO_WIDTH * 0.7)
    dy2 = (yy - 1350.0) / 480.0
    g2 = 0.55 * np.exp(-(dx2 * dx2 + dy2 * dy2) * 1.6)

    glow_mask = np.clip(g1 + g2, 0.0, 1.0)[..., None]
    base_rgb = np.array(theme.bg, dtype=np.float32)[None, None, :]
    glow_rgb = np.array(theme.glow, dtype=np.float32)[None, None, :]
    arr = np.clip(base_rgb * (1.0 - glow_mask) + glow_rgb * glow_mask, 0, 255).astype(np.uint8)

    img = Image.fromarray(arr, mode="RGB")

    # Crisp architectural dot matrix (every 40px)
    draw = ImageDraw.Draw(img)
    dot_col = tuple(min(255, c + 16) for c in theme.bg)
    for x in range(20, VIDEO_WIDTH, 40):
        for y in range(20, VIDEO_HEIGHT, 40):
            draw.ellipse([(x - 1, y - 1), (x + 1, y + 1)], fill=dot_col)

    # Soft Gaussian drop shadows for main animation card & code panel
    shadow_layer = Image.new("RGBA", (VIDEO_WIDTH, VIDEO_HEIGHT), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    sd.rounded_rectangle([(CARD_X0 + 4, CARD_Y0 + 12), (CARD_X1 + 4, CARD_Y1 + 18)], radius=30, fill=(0, 0, 0, 145))
    sd.rounded_rectangle([(56, 1058), (VIDEO_WIDTH - 48, 1492)], radius=24, fill=(0, 0, 0, 145))
    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=18))

    img_rgba = Image.alpha_composite(img.convert("RGBA"), shadow_layer)
    out_draw = ImageDraw.Draw(img_rgba)

    # Static glass frames with subtle specular top edge
    out_draw.rounded_rectangle(
        [(CARD_X0, CARD_Y0), (CARD_X1, CARD_Y1)],
        radius=30,
        fill=(*theme.card_bg, 238),
        outline=theme.card_border,
        width=2,
    )
    out_draw.line([(CARD_X0 + 36, CARD_Y0 + 1), (CARD_X1 - 36, CARD_Y0 + 1)], fill=(*theme.accent, 140), width=2)

    return img_rgba.convert("RGB")


def create_base_canvas(
    theme: ThemePalette,
    topic_title: str,
    scene_heading: str,
    global_progress: float,
    scene_idx: int,
    total_scenes: int,
    theme_name: str = "dark_neon",
    heading_t: float = 1.0,
) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create the 1080x1920 vertical frame from cached atmospheric backdrop."""
    img = _cached_backdrop(theme_name).copy()
    draw = ImageDraw.Draw(img)

    # Top glowing progress track
    bar_x0, bar_x1 = 52, VIDEO_WIDTH - 52
    bar_w = bar_x1 - bar_x0
    draw.rounded_rectangle([(bar_x0, 72), (bar_x1, 84)], radius=6, fill=(28, 38, 58))
    fill_x = bar_x0 + int(bar_w * max(0.02, min(1.0, global_progress)))
    draw.rounded_rectangle([(bar_x0, 72), (fill_x, 84)], radius=6, fill=theme.accent)
    # Leading bright tip dot
    draw.ellipse([(fill_x - 7, 71), (fill_x + 7, 85)], fill=theme.text)

    # Brand pill + step indicator
    f_badge = get_font("bold", 24)
    f_step = get_font("mono", 24)
    badge_txt = "HINGLISH DSA"
    bb = draw.textbbox((0, 0), badge_txt, font=f_badge)
    draw.rounded_rectangle(
        [(52, 106), (52 + (bb[2] - bb[0]) + 46, 150)],
        radius=22,
        fill=theme.accent_dim,
        outline=theme.accent,
        width=2,
    )
    draw.text((75, 115), badge_txt, font=f_badge, fill=theme.accent)
    draw.text((VIDEO_WIDTH - 196, 115), f"STEP {scene_idx + 1}/{total_scenes}", font=f_step, fill=theme.muted)

    # Animated kinetic scene heading slide-in
    ease_h = ease_out_cubic(min(1.0, heading_t / 0.28)) if heading_t < 0.28 else 1.0
    slide_y = int((1.0 - ease_h) * 18)

    heading = scene_heading.strip()
    head_size = 50
    f_head = get_font("bold", head_size)
    while head_size > 30 and draw.textbbox((0, 0), heading, font=f_head)[2] > (VIDEO_WIDTH - 104):
        head_size -= 4
        f_head = get_font("bold", head_size)
    draw.text((52, 178 + slide_y), heading, font=f_head, fill=theme.text)
    f_sub = get_font("sans", 27)
    draw.text((52, 244), topic_title, font=f_sub, fill=theme.muted)
    accent_w = int(lerp(40, 220, ease_h))
    draw.rounded_rectangle([(52, 288), (52 + accent_w, 294)], radius=3, fill=theme.accent)

    return img, draw


# ---------------------------------------------------------------------------
# 2x Supersampled Anti-Aliased Vector Card Helpers
# ---------------------------------------------------------------------------

def new_card_layer_2x() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    """Create a 2x RGBA transparent canvas matching the main animation card."""
    layer = Image.new("RGBA", (CARD_W * 2, CARD_H * 2), (0, 0, 0, 0))
    return layer, ImageDraw.Draw(layer)


def composite_card_2x(base_img: Image.Image, layer_2x: Image.Image) -> None:
    """Downsample 2x vector layer with anti-aliasing and alpha-composite onto base_img."""
    smooth = layer_2x.resize((CARD_W, CARD_H), Image.Resampling.BILINEAR)
    base_rgba = base_img.convert("RGBA")
    base_rgba.alpha_composite(smooth, dest=(CARD_X0, CARD_Y0))
    base_img.paste(base_rgba.convert("RGB"))


def draw_bezier_arrow_2x(
    draw: ImageDraw.ImageDraw,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    color: tuple[int, int, int, int] | tuple[int, int, int],
    width: int = 8,
    progress: float = 1.0,
    head_size: float = 24.0,
    steps: int = 28,
) -> tuple[float, float]:
    """Draw a smooth quadratic Bezier curve with a vector arrowhead in 2x card coords."""
    progress = max(0.0, min(1.0, progress))
    if progress <= 0.02:
        return p0
    col = (*color[:3], 255) if len(color) == 3 else color
    n_pts = max(2, int(steps * progress))
    pts: list[tuple[float, float]] = []
    for k in range(n_pts + 1):
        u = (k / steps)
        if u > progress:
            u = progress
        x = (1 - u) ** 2 * p0[0] + 2 * (1 - u) * u * p1[0] + u ** 2 * p2[0]
        y = (1 - u) ** 2 * p0[1] + 2 * (1 - u) * u * p1[1] + u ** 2 * p2[1]
        pts.append((x, y))
    if len(pts) >= 2:
        draw.line(pts, fill=col, width=width, joint="curve")
        x_end, y_end = pts[-1]
        x_prev, y_prev = pts[-2]
        ang = math.atan2(y_end - y_prev, x_end - x_prev)
        left = (x_end - head_size * math.cos(ang - 0.45), y_end - head_size * math.sin(ang - 0.45))
        right = (x_end - head_size * math.cos(ang + 0.45), y_end - head_size * math.sin(ang + 0.45))
        draw.polygon([(x_end, y_end), left, right], fill=col)
        return x_end, y_end
    return p0


def draw_vector_pointer_2x(
    draw: ImageDraw.ImageDraw,
    cx: float,
    tip_y: float,
    label: str,
    color: tuple[int, int, int],
    pointing_down: bool = True,
) -> None:
    """Draw a crisp pill badge + tapered vector pointer triangle in 2x card coords."""
    f_lbl = get_font("bold", 42)
    bb = draw.textbbox((0, 0), label, font=f_lbl)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + 44, th + 24

    if pointing_down:
        pill_y1 = tip_y - 24
        pill_y0 = pill_y1 - ph
        draw.rounded_rectangle([(cx - pw / 2, pill_y0), (cx + pw / 2, pill_y1)], radius=22, fill=(*color, 240))
        draw.text((cx - tw / 2, pill_y0 + 8), label, font=f_lbl, fill=(10, 14, 24, 255))
        draw.polygon([(cx, tip_y), (cx - 16, pill_y1 - 2), (cx + 16, pill_y1 - 2)], fill=(*color, 240))
    else:
        pill_y0 = tip_y + 24
        pill_y1 = pill_y0 + ph
        draw.rounded_rectangle([(cx - pw / 2, pill_y0), (cx + pw / 2, pill_y1)], radius=22, fill=(*color, 240))
        draw.text((cx - tw / 2, pill_y0 + 8), label, font=f_lbl, fill=(10, 14, 24, 255))
        draw.polygon([(cx, tip_y), (cx - 16, pill_y0 + 2), (cx + 16, pill_y0 + 2)], fill=(*color, 240))


def draw_glow_box_2x(
    draw: ImageDraw.ImageDraw,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    radius: int,
    fill: tuple[int, int, int, int],
    border: tuple[int, int, int],
    border_w: int = 5,
    glow: bool = False,
) -> None:
    """Draw a rounded card with optional soft multi-ring neon halo in 2x coords."""
    if glow:
        for expand, alpha in [(16, 35), (8, 70)]:
            draw.rounded_rectangle(
                [(x0 - expand, y0 - expand), (x1 + expand, y1 + expand)],
                radius=radius + expand,
                outline=(*border, alpha),
                width=6,
            )
    draw.rounded_rectangle([(x0, y0), (x1, y1)], radius=radius, fill=fill, outline=(*border, 255), width=border_w)


# ---------------------------------------------------------------------------
# Code Panel, Kinetic Reels Subtitles, Complexity Footer, Matplotlib Chart
# ---------------------------------------------------------------------------

PY_KEYWORDS = {
    "def", "return", "for", "in", "if", "else", "elif", "while",
    "break", "and", "or", "not", "None", "True", "False", "class",
}


def draw_code_panel(
    draw: ImageDraw.ImageDraw,
    theme: ThemePalette,
    code: str,
    highlight_lines: Iterable[int],
    watch_note: str = "",
    top: int = 1048,
    bottom: int = 1480,
) -> None:
    """Render macOS-style Python code editor with glowing execution bar & optional watch badge."""
    hl_set = set(highlight_lines)
    draw.rounded_rectangle(
        [(52, top), (VIDEO_WIDTH - 52, bottom)],
        radius=24,
        fill=theme.code_bg,
        outline=theme.card_border,
        width=2,
    )

    for idx, col in enumerate([(248, 113, 113), (251, 191, 36), (52, 211, 153)]):
        cx = 88 + idx * 24
        cy = top + 26
        draw.ellipse([(cx - 7, cy - 7), (cx + 7, cy + 7)], fill=col)
    f_hdr = get_font("mono", 22)
    draw.text((174, top + 14), "solution.py", font=f_hdr, fill=theme.muted)

    if watch_note:
        wb = draw.textbbox((0, 0), watch_note, font=f_hdr)
        ww = wb[2] - wb[0] + 28
        wx0 = VIDEO_WIDTH - 76 - ww
        draw.rounded_rectangle([(wx0, top + 8), (VIDEO_WIDTH - 76, top + 40)], radius=12, fill=theme.accent_dim, outline=theme.accent, width=1)
        draw.text((wx0 + 14, top + 12), watch_note, font=f_hdr, fill=theme.warn)

    draw.line([(52, top + 48), (VIDEO_WIDTH - 52, top + 48)], fill=theme.card_border, width=1)

    lines = code.splitlines()
    max_lines = 11
    if len(lines) > max_lines:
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
                [(64, y - 3), (VIDEO_WIDTH - 64, y + line_h - 4)],
                radius=8,
                fill=theme.accent_dim,
            )
            draw.rectangle([(64, y - 3), (72, y + line_h - 4)], fill=theme.accent)

        draw.text((84, y), f"{line_no:2d}", font=f_code, fill=(100, 116, 139))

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
    """Draw crisp Time & Space complexity pills at the bottom safe margin."""
    f_pill = get_font("bold", 28)
    y0, y1 = 1756, 1824
    w_time = 3 if emphasize else 2
    t_clean = re.sub(r"^\s*time\s*:?\s*", "", time_str, flags=re.IGNORECASE).strip()
    s_clean = re.sub(r"^\s*space\s*:?\s*", "", space_str, flags=re.IGNORECASE).strip()

    draw.rounded_rectangle([(52, y0), (520, y1)], radius=18, fill=(16, 52, 46), outline=theme.success, width=w_time)
    draw.text((82, y0 + 17), f"Time: {t_clean}", font=f_pill, fill=theme.success)

    draw.rounded_rectangle([(560, y0), (VIDEO_WIDTH - 52, y1)], radius=18, fill=theme.accent_dim, outline=theme.accent, width=w_time)
    draw.text((590, y0 + 17), f"Space: {s_clean}", font=f_pill, fill=theme.accent)


def draw_subtitle_overlay(
    draw: ImageDraw.ImageDraw,
    theme: ThemePalette,
    words: list[str],
    active_word_idx: int,
) -> None:
    """Render modern creator-style bold kinetic subtitles with active-word gold highlight pill."""
    if not words:
        return
    f_sub = get_font("bold", 45)
    full_line = " ".join(words)
    total_bbox = draw.textbbox((0, 0), full_line, font=f_sub)
    text_w = total_bbox[2] - total_bbox[0]
    text_h = total_bbox[3] - total_bbox[1]

    if text_w > 860 and len(words) > 2:
        mid = len(words) // 2
        lines = [words[:mid], words[mid:]]
    else:
        lines = [words]

    cx = VIDEO_WIDTH // 2
    cy = 1608
    line_step = text_h + 24
    y_start = cy - ((len(lines) - 1) * line_step) // 2 - text_h // 2

    word_cursor = 0
    for row_words in lines:
        row_str = " ".join(row_words)
        rb = draw.textbbox((0, 0), row_str, font=f_sub)
        rw = rb[2] - rb[0]
        x = cx - rw // 2
        for w in row_words:
            wb = draw.textbbox((x, y_start), w, font=f_sub)
            w_width = wb[2] - wb[0]
            if word_cursor == active_word_idx:
                draw.rounded_rectangle(
                    [(x - 10, y_start - 4), (x + w_width + 10, y_start + text_h + 12)],
                    radius=14,
                    fill=theme.warn,
                )
                draw.text((x, y_start), w, font=f_sub, fill=(10, 14, 24))
            else:
                draw.text(
                    (x, y_start),
                    w,
                    font=f_sub,
                    fill=theme.text,
                    stroke_width=5,
                    stroke_fill=(6, 10, 18),
                )
            adv = draw.textbbox((x, y_start), w + " ", font=f_sub)
            x = adv[2]
            word_cursor += 1
        y_start += line_step


@lru_cache(maxsize=8)
def render_complexity_chart(highlight_label: str, theme_name: str = "dark_neon") -> Image.Image:
    """Render a high-DPI dark-mode Big-O growth comparison chart using Matplotlib."""
    theme = get_theme(theme_name)
    fig, ax = plt.subplots(figsize=(9.0, 4.9), dpi=115)
    bg_hex = "#{:02x}{:02x}{:02x}".format(*theme.card_bg)
    fig.patch.set_facecolor(bg_hex)
    ax.set_facecolor("#0B1120")

    n = np.linspace(1, 30, 90)
    curves = [
        ("O(1)", np.ones_like(n), "#38BDF8"),
        ("O(log n)", np.log2(n) * 3.0, "#34D399"),
        ("O(n)", n * 1.1, "#FBBF24"),
        ("O(n^2)", (n ** 2) * 0.08, "#F87171"),
    ]
    m_hl = re.search(r"o\([^)]+\)", highlight_label.replace(" ", "").lower())
    hl_clean = m_hl.group(0) if m_hl else highlight_label.replace(" ", "").lower()

    for label, y, color in curves:
        is_hl = label.replace(" ", "").lower() == hl_clean
        ax.plot(
            n,
            y,
            label=label,
            color=color,
            linewidth=4.6 if is_hl else 1.8,
            alpha=1.0 if is_hl else 0.38,
            zorder=5 if is_hl else 2,
        )
        if is_hl:
            ax.fill_between(n, 0, y, color=color, alpha=0.14, zorder=3)
            ax.scatter([n[-1]], [y[-1]], color=color, s=90, zorder=6, edgecolors="#F8FAFC", linewidths=1.5)

    ax.set_ylim(0, 38)
    ax.set_xlim(1, 30)
    ax.set_title("Time Complexity Scaling (n vs Operations)", color="#F8FAFC", fontsize=14, fontweight="bold", pad=12)
    ax.set_xlabel("Input Size (n)", color="#94A3B8", fontsize=11)
    ax.set_ylabel("Operations", color="#94A3B8", fontsize=11)
    ax.tick_params(colors="#94A3B8", labelsize=10)
    for spine in ax.spines.values():
        spine.set_color("#334155")
    ax.grid(color="#1E293B", linestyle="--", linewidth=0.8)
    leg = ax.legend(loc="upper left", frameon=True, facecolor="#0F172A", edgecolor="#475569", fontsize=11)
    for txt in leg.get_texts():
        txt.set_color("#F8FAFC")

    buf = io.BytesIO()
    plt.tight_layout()
    fig.savefig(buf, format="png", facecolor=bg_hex)
    plt.close(fig)
    buf.seek(0)
    return Image.open(buf).convert("RGB")
