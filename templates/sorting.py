"""Studio-grade 2x vector Sorting (Bubble Sort) animated bar swap template."""

from __future__ import annotations

from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates.base import (
    CARD_X0,
    CARD_Y0,
    ThemePalette,
    composite_card_2x,
    draw_glow_box_2x,
    ease_in_out_cubic,
    get_font,
    lerp,
    new_card_layer_2x,
    render_complexity_chart,
)


def _bubble_states(arr: list[int]) -> list[tuple[list[int], int, int, int, bool]]:
    a = list(arr)
    n = len(a)
    frames: list[tuple[list[int], int, int, int, bool]] = [(list(a), 0, 1, n, False)]
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            do_swap = a[j] > a[j + 1]
            frames.append((list(a), j, j + 1, n - i, do_swap))
            if do_swap:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                frames.append((list(a), j, j + 1, n - i, False))
        if not swapped:
            break
    frames.append((list(a), -1, -1, 0, False))
    return frames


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
        draw.text((CARD_X0 + 75, CARD_Y0 + 574), "Worst: O(n^2)  |  Best (sorted): O(n)  |  Space: O(1)", font=get_font("bold", 29), fill=theme.warn)
        return

    layer, d2 = new_card_layer_2x()
    states = _bubble_states([5, 1, 4, 2, 8])
    f_lbl = get_font("bold", 52)
    f_val = get_font("bold", 68)

    if stage in {"hook", "problem"}:
        idx, sub_t = 0, 0.0
    elif stage == "intuition":
        pos = t * (len(states) - 1)
        idx = min(len(states) - 1, int(pos))
        sub_t = pos - idx
    else:
        idx, sub_t = len(states) - 1, 0.0

    arr, j, j1, sorted_from, is_swapping = states[idx]
    d2.text((88, 64), f"Bubble Sort Trace: {arr}", font=f_lbl, fill=(*theme.accent, 255))

    bar_w = 210
    gap = 92
    start_x = (1952 - (len(arr) * bar_w + (len(arr) - 1) * gap)) // 2
    base_y = 1040
    max_h = 740

    for k, val in enumerate(arr):
        x = float(start_x + k * (bar_w + gap))
        y_hop = 0.0
        if is_swapping and k == j:
            sw = ease_in_out_cubic(sub_t)
            x = lerp(x, start_x + (j + 1) * (bar_w + gap), sw)
            y_hop = -38.0 * (4 * sw * (1 - sw))
        elif is_swapping and k == j1:
            sw = ease_in_out_cubic(sub_t)
            x = lerp(x, start_x + j * (bar_w + gap), sw)
            y_hop = 24.0 * (4 * sw * (1 - sw))

        h = int((val / 8.0) * max_h)
        y0 = base_y - h + y_hop
        is_sorted = k >= sorted_from
        is_cmp = k in (j, j1)
        col = theme.success if is_sorted else (theme.warn if is_cmp else theme.accent)
        draw_glow_box_2x(d2, x, y0, x + bar_w, base_y + y_hop, radius=28, fill=(*col, 235), border=col, border_w=4, glow=is_cmp)
        d2.text((x + 82, base_y + 32), str(val), font=f_val, fill=(*theme.text, 255))

    status = "Sorted: [1, 2, 4, 5, 8]" if sorted_from == 0 else f"Comparing indices [{j}] & [{j1}]"
    d2.text((88, 1246), status, font=f_lbl, fill=(*(theme.success if sorted_from == 0 else theme.warn), 255))
    composite_card_2x(img, layer)
