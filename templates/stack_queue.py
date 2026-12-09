"""Stack & Queue animation template (Valid Parentheses LIFO trace)."""

from __future__ import annotations

from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates.base import ThemePalette, get_font, render_complexity_chart


def render_scene(
    img: Image.Image,
    draw: ImageDraw.ImageDraw,
    theme: ThemePalette,
    scene: SceneSpec,
    t: float,
    script: ReelScript,
) -> None:
    stage = scene.visual_stage.lower()
    if stage == "complexity":
        chart = render_complexity_chart(script.complexity.time, theme_name="dark_neon")
        img.paste(chart.resize((880, 490)), (100, 355))
        draw.text((140, 885), "Each bracket pushed/popped once => O(n)", font=get_font("bold", 32), fill=theme.success)
        return

    chars = list("({[]})")
    steps = [
        (0, ["("], "Push '(' onto stack"),
        (1, ["(", "{"], "Push '{' onto stack"),
        (2, ["(", "{", "["], "Push '[' onto stack"),
        (3, ["(", "{"], "Match ']' == '[' -> Pop!"),
        (4, ["("], "Match '}' == '{' -> Pop!"),
        (5, [], "Match ')' == '(' -> Pop!"),
    ]

    if stage == "hook":
        s_idx = 2
    elif stage == "problem":
        s_idx = 0
    elif stage == "intuition":
        s_idx = min(len(steps) - 1, int(t * len(steps)))
    else:
        s_idx = len(steps) - 1

    cur_i, stack, msg = steps[s_idx]
    f_lbl = get_font("bold", 28)
    f_ch = get_font("mono", 44)

    draw.text((96, 354), 'Input String:  s = "({[]})"', font=f_lbl, fill=theme.accent)

    # Top character strip
    box_w = 104
    gap = 20
    start_x = (1080 - (len(chars) * box_w + (len(chars) - 1) * gap)) // 2
    cy = 430
    for idx, ch in enumerate(chars):
        x0 = start_x + idx * (box_w + gap)
        is_cur = idx == cur_i
        is_done = idx < cur_i
        border = theme.warn if is_cur else (theme.success if is_done else theme.card_border)
        fill = theme.accent_dim if is_cur else ((16, 52, 46) if is_done else (26, 34, 54))
        draw.rounded_rectangle([(x0, cy), (x0 + box_w, cy + 96)], radius=14, fill=fill, outline=border, width=3)
        draw.text((x0 + 38, cy + 20), ch, font=f_ch, fill=theme.text)

    # Vertical Stack Bucket
    sx0, sx1 = 360, 720
    sy0, sy1 = 580, 900
    draw.text((120, 620), "STACK\n(LIFO)", font=f_lbl, fill=theme.muted)
    draw.line([(sx0, sy0), (sx0, sy1), (sx1, sy1), (sx1, sy0)], fill=theme.accent, width=5)

    if not stack:
        draw.text((430, 730), "EMPTY => True!", font=f_lbl, fill=theme.success)
    else:
        item_h = 74
        for level, sym in enumerate(stack):
            iy1 = sy1 - 16 - level * (item_h + 12)
            iy0 = iy1 - item_h
            draw.rounded_rectangle([(sx0 + 26, iy0), (sx1 - 26, iy1)], radius=12, fill=theme.accent_dim, outline=theme.warn, width=3)
            draw.text((525, iy0 + 12), sym, font=f_ch, fill=theme.text)

    draw.text((96, 940), msg, font=f_lbl, fill=theme.success if not stack else theme.warn)
