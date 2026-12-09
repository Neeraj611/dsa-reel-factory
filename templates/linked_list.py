"""Studio-grade 2x vector Linked List reversal animation template."""

from __future__ import annotations

from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates.base import (
    CARD_X0,
    CARD_Y0,
    ThemePalette,
    composite_card_2x,
    draw_bezier_arrow_2x,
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
        draw.text((CARD_X0 + 75, CARD_Y0 + 574), "In-Place Pointer Flipping  =>  O(n) Time, O(1) Space", font=get_font("bold", 29), fill=theme.success)
        return

    layer, d2 = new_card_layer_2x()
    vals = [1, 2, 3, 4]
    f_lbl = get_font("bold", 52)
    f_val = get_font("bold", 82)

    if stage == "hook":
        flipped_count, curr_idx = 0, 0
        msg = "Reverse links in-place with prev, curr, nxt!"
    elif stage == "problem":
        flipped_count, curr_idx = 0, 0
        msg = "Start: prev = None, curr = head (1)"
    elif stage == "intuition":
        flipped_count = min(4, int(t * 4.5))
        curr_idx = min(3, flipped_count)
        msg = f"Flipping node {vals[curr_idx]}: curr.next = prev"
    else:
        flipped_count, curr_idx = 4, -1
        msg = "Reversed: 4 -> 3 -> 2 -> 1 -> None!"

    d2.text((88, 64), "Singly Linked List Nodes", font=f_lbl, fill=(*theme.accent, 255))

    node_w, node_h = 264, 212
    gap = 180
    start_x = (1952 - (4 * node_w + 3 * gap)) // 2
    cy = 480

    for idx, val in enumerate(vals):
        x0 = start_x + idx * (node_w + gap)
        x1 = x0 + node_w
        is_flipped = idx < flipped_count
        is_curr = idx == curr_idx
        border = theme.success if is_flipped else (theme.warn if is_curr else theme.accent)
        fill = (16, 62, 54, 240) if is_flipped else ((*theme.accent_dim, 240) if is_curr else (24, 34, 56, 235))
        draw_glow_box_2x(d2, x0, cy, x1, cy + node_h, radius=42, fill=fill, border=border, border_w=6, glow=(is_flipped or is_curr))
        d2.text((x0 + 106, cy + 56), str(val), font=f_val, fill=(*theme.text, 255))

        if idx < 3:
            ax0 = x1 + 14
            ax1 = x1 + gap - 14
            ay = cy + node_h / 2
            if idx < flipped_count - 1 or (flipped_count == 4):
                draw_bezier_arrow_2x(d2, (ax1, ay), ((ax0 + ax1) / 2, ay - 60), (ax0, ay), color=theme.success, width=10, progress=1.0, head_size=26)
            elif idx == flipped_count - 1 and flipped_count > 0:
                draw_bezier_arrow_2x(d2, (ax0, ay), ((ax0 + ax1) / 2, ay), (ax1, ay), color=theme.warn, width=6, progress=0.5, head_size=20)
            else:
                draw_bezier_arrow_2x(d2, (ax0, ay), ((ax0 + ax1) / 2, ay), (ax1, ay), color=theme.accent, width=10, progress=1.0, head_size=26)

        if idx == curr_idx:
            draw_vector_pointer_2x(d2, x0 + node_w / 2, cy - 18, "curr", theme.warn, pointing_down=True)
        if idx == flipped_count - 1:
            draw_vector_pointer_2x(d2, x0 + node_w / 2, cy + node_h + 18, "prev", theme.success, pointing_down=False)

    draw_glow_box_2x(d2, 88, 950, 1864, 1130, radius=30, fill=(13, 20, 38, 240), border=theme.card_border, border_w=3)
    d2.text((140, 1008), msg, font=f_lbl, fill=(*(theme.success if flipped_count == 4 else theme.warn), 255))
    composite_card_2x(img, layer)
