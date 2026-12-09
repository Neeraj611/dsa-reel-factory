"""Studio-grade 2x vector Binary Search template (L, M, R pointers & halving)."""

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
    ease_in_out_cubic,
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
        draw.text((CARD_X0 + 95, CARD_Y0 + 574), "Search Space Halved Each Step => O(log n)", font=get_font("bold", 32), fill=theme.success)
        return

    layer, d2 = new_card_layer_2x()
    nums = [2, 5, 8, 12, 16, 23, 38]
    target = 23
    f_lbl = get_font("bold", 52)
    f_val = get_font("bold", 72)
    f_idx = get_font("mono", 40)

    d2.text((88, 64), "Sorted Array", font=f_lbl, fill=(*theme.muted, 255))
    draw_glow_box_2x(d2, 1340, 46, 1864, 158, radius=36, fill=(*theme.accent_dim, 240), border=theme.accent, border_w=4)
    d2.text((1396, 70), f"target = {target}", font=f_lbl, fill=(*theme.accent, 255))

    box_w, box_h = 224, 224
    gap = 28
    start_x = (1952 - (len(nums) * box_w + (len(nums) - 1) * gap)) // 2
    box_y = 380

    if stage in {"hook", "problem"}:
        left, right, mid = 0, 6, 3
        left_f, right_f, mid_f = 0.0, 6.0, 3.0
        msg = "Initial range: L=0, R=6, mid=3 (nums[3]=12)"
    elif stage == "intuition":
        if t < 0.42:
            left, right, mid = 0, 6, 3
            left_f, right_f, mid_f = 0.0, 6.0, 3.0
            msg = "12 < 23  =>  Discard left half! L = mid + 1"
        else:
            glide = ease_in_out_cubic(min(1.0, (t - 0.42) / 0.30))
            left, right, mid = (4, 6, 5) if glide > 0.6 else (0, 6, 3)
            left_f = lerp(0.0, 4.0, glide)
            right_f = 6.0
            mid_f = lerp(3.0, 5.0, glide)
            msg = "New range: L=4, R=6, mid=5 (nums[5]=23!)"
    else:
        left, right, mid = 4, 6, 5
        left_f, right_f, mid_f = 4.0, 6.0, 5.0
        msg = "nums[5] == 23   =>   Return index 5!"

    for idx, val in enumerate(nums):
        x0 = start_x + idx * (box_w + gap)
        x1 = x0 + box_w
        active = left <= idx <= right
        is_mid = idx == mid
        is_found = is_mid and val == target
        fill = (16, 66, 56, 245) if is_found else ((*theme.accent_dim, 245) if is_mid else ((24, 34, 56, 235) if active else (14, 18, 28, 160)))
        border = theme.success if is_found else (theme.warn if is_mid else (theme.card_border if active else (34, 42, 62)))
        txt_col = (*theme.text, 255) if active else (75, 85, 99, 190)
        draw_glow_box_2x(d2, x0, box_y, x1, box_y + box_h, radius=28, fill=fill, border=border, border_w=7 if is_mid else 3, glow=(is_found or is_mid))

        s = str(val)
        vb = d2.textbbox((0, 0), s, font=f_val)
        d2.text((x0 + (box_w - (vb[2] - vb[0])) / 2, box_y + 68), s, font=f_val, fill=txt_col)
        d2.text((x0 + 76, box_y + box_h + 22), f"[{idx}]", font=f_idx, fill=(*theme.muted, 255) if active else (75, 85, 99, 190))

    draw_vector_pointer_2x(d2, start_x + left_f * (box_w + gap) + box_w / 2, box_y - 20, "L", theme.accent, pointing_down=True)
    draw_vector_pointer_2x(d2, start_x + mid_f * (box_w + gap) + box_w / 2, box_y - 20, "M", theme.warn, pointing_down=True)
    draw_vector_pointer_2x(d2, start_x + right_f * (box_w + gap) + box_w / 2, box_y - 20, "R", theme.danger, pointing_down=True)

    draw_glow_box_2x(d2, 88, 840, 1864, 1020, radius=30, fill=(13, 20, 38, 240), border=theme.success if mid == 5 else theme.accent, border_w=4)
    d2.text((140, 898), msg, font=f_lbl, fill=(*(theme.success if mid == 5 else theme.warn), 255))
    d2.text((88, 1140), "7 elements -> Found in just 2 comparisons!", font=f_lbl, fill=(*theme.muted, 255))
    composite_card_2x(img, layer)
