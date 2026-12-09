"""Studio-grade 2x vector Arrays / Kadane's Maximum Subarray template."""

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
    ease_out_cubic,
    get_font,
    lerp,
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
        draw.text((CARD_X0 + 110, CARD_Y0 + 574), "Single O(n) Scan   |   O(1) Extra Space", font=get_font("bold", 34), fill=theme.success)
        return

    layer, d2 = new_card_layer_2x()
    nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    f_lbl = get_font("bold", 52)
    f_val = get_font("bold", 64)
    f_big = get_font("bold", 104)

    steps = [
        (0, 0, 0, -2, -2),
        (1, 1, 1, 1, 1),
        (2, 1, 2, -2, 1),
        (3, 3, 3, 4, 4),
        (4, 3, 4, 3, 4),
        (5, 3, 5, 5, 5),
        (6, 3, 6, 6, 6),
        (7, 3, 7, 1, 6),
        (8, 3, 8, 5, 6),
    ]

    if stage == "hook":
        step_idx = min(6, int((t * 6.5)))
    elif stage == "problem":
        step_idx = 0
    elif stage == "intuition":
        step_idx = min(6, int(t * 7.0))
    else:
        step_idx = 6

    cur_i, w_s, w_e, c_sum, b_sum = steps[step_idx]
    if stage in {"code", "step"}:
        w_s, w_e = 3, 6

    d2.text((88, 64), "Kadane's Sliding Window Trace", font=f_lbl, fill=(*theme.accent, 255))

    box_w, box_h = 176, 204
    gap = 20
    start_x = (1952 - (len(nums) * box_w + (len(nums) - 1) * gap)) // 2
    box_y = 286

    # Glowing window outline around [w_s..w_e]
    fx0 = start_x + w_s * (box_w + gap) - 16
    fx1 = start_x + w_e * (box_w + gap) + box_w + 16
    draw_glow_box_2x(d2, fx0, box_y - 22, fx1, box_y + box_h + 22, radius=32, fill=(16, 62, 54, 65), border=theme.success, border_w=6, glow=True)

    for idx, val in enumerate(nums):
        x0 = start_x + idx * (box_w + gap)
        x1 = x0 + box_w
        in_win = w_s <= idx <= w_e
        is_cur = idx == cur_i
        fill = (16, 66, 56, 240) if in_win else (24, 34, 56, 235)
        border = theme.warn if is_cur else (theme.success if in_win else theme.card_border)
        draw_glow_box_2x(d2, x0, box_y, x1, box_y + box_h, radius=24, fill=fill, border=border, border_w=6 if is_cur else 3, glow=is_cur)
        s = str(val)
        vb = d2.textbbox((0, 0), s, font=f_val)
        d2.text((x0 + (box_w - (vb[2] - vb[0])) / 2, box_y + 62), s, font=f_val, fill=(*theme.text, 255))

    px = start_x + cur_i * (box_w + gap) + box_w / 2
    draw_vector_pointer_2x(d2, px, box_y - 26, f"i={cur_i}", theme.warn, pointing_down=True)

    draw_glow_box_2x(d2, 88, 660, 920, 976, radius=34, fill=(15, 23, 42, 240), border=theme.warn, border_w=4)
    d2.text((150, 706), "curr_sum", font=f_lbl, fill=(*theme.muted, 255))
    d2.text((150, 792), str(c_sum), font=f_big, fill=(*theme.warn, 255))

    draw_glow_box_2x(d2, 1020, 660, 1864, 976, radius=34, fill=(16, 58, 50, 245), border=theme.success, border_w=5, glow=True)
    d2.text((1084, 706), "best_sum", font=f_lbl, fill=(*theme.muted, 255))
    d2.text((1084, 792), str(b_sum), font=f_big, fill=(*theme.success, 255))

    d2.text((88, 1094), "Winning Subarray: [4, -1, 2, 1]  =>  Sum = 6", font=get_font("mono", 48), fill=(*theme.text, 255))
    d2.text((88, 1216), "Drop negative prefix, restart fresh at nums[i]!", font=f_lbl, fill=(*theme.accent, 255))
    composite_card_2x(img, layer)
