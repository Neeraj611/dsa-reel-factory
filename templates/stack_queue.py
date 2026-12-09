"""Studio-grade 2x vector Stack & Queue (Valid Parentheses LIFO) template."""

from __future__ import annotations

from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates.base import (
    CARD_X0,
    CARD_Y0,
    ThemePalette,
    composite_card_2x,
    draw_glow_box_2x,
    draw_vector_pointer_2x,
    get_font,
    new_card_layer_2x,
    render_complexity_chart,
)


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
        chart = render_complexity_chart(script.complexity.time)
        img.paste(chart.resize((888, 494)), (CARD_X0 + 44, CARD_Y0 + 34))
        draw.text((CARD_X0 + 100, CARD_Y0 + 574), "Each bracket pushed/popped once => O(n)", font=get_font("bold", 32), fill=theme.success)
        return

    layer, d2 = new_card_layer_2x()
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
    f_lbl = get_font("bold", 52)
    f_ch = get_font("mono", 82)

    d2.text((88, 64), 'Input String:   s = "({[]})"', font=f_lbl, fill=(*theme.accent, 255))

    box_w = 200
    gap = 40
    start_x = (1952 - (len(chars) * box_w + (len(chars) - 1) * gap)) // 2
    cy = 240
    for idx, ch in enumerate(chars):
        x0 = start_x + idx * (box_w + gap)
        is_cur = idx == cur_i
        is_done = idx < cur_i
        border = theme.warn if is_cur else (theme.success if is_done else theme.card_border)
        fill = (*theme.accent_dim, 240) if is_cur else ((16, 62, 54, 235) if is_done else (24, 34, 56, 235))
        draw_glow_box_2x(d2, x0, cy, x0 + box_w, cy + 186, radius=26, fill=fill, border=border, border_w=6, glow=is_cur)
        d2.text((x0 + 72, cy + 38), ch, font=f_ch, fill=(*theme.text, 255))
    draw_vector_pointer_2x(d2, start_x + cur_i * (box_w + gap) + box_w / 2, cy - 16, "ch", theme.warn, pointing_down=True)

    sx0, sx1 = 680, 1272
    sy0, sy1 = 540, 1180
    d2.text((220, 620), "STACK\n(LIFO)", font=f_lbl, fill=(*theme.muted, 255))
    d2.line([(sx0, sy0), (sx0, sy1), (sx1, sy1), (sx1, sy0)], fill=(*theme.accent, 255), width=10)

    if not stack:
        d2.text((774, 830), "EMPTY => True!", font=f_lbl, fill=(*theme.success, 255))
    else:
        item_h = 148
        for level, sym in enumerate(stack):
            iy1 = sy1 - 30 - level * (item_h + 22)
            iy0 = iy1 - item_h
            draw_glow_box_2x(d2, sx0 + 48, iy0, sx1 - 48, iy1, radius=22, fill=(*theme.accent_dim, 245), border=theme.warn, border_w=5, glow=(level == len(stack) - 1))
            d2.text((948, iy0 + 24), sym, font=f_ch, fill=(*theme.text, 255))

    d2.text((88, 1256), msg, font=f_lbl, fill=(*(theme.success if not stack else theme.warn), 255))
    composite_card_2x(img, layer)
