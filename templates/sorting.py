"""Sorting (Bubble Sort) animated bar swap template."""

from __future__ import annotations

from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates.base import ThemePalette, ease_out_cubic, get_font, lerp, render_complexity_chart


def _bubble_states(arr: list[int]) -> list[tuple[list[int], int, int, int, bool]]:
    """Precompute exact swap frames: (state, j, j+1, sorted_from, swapped)."""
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
        chart = render_complexity_chart(script.complexity.time, theme_name="dark_neon")
        img.paste(chart.resize((880, 490)), (100, 355))
        draw.text((130, 885), "Worst: O(n^2)  |  Best (sorted): O(n)  |  Space: O(1)", font=get_font("bold", 30), fill=theme.warn)
        return

    states = _bubble_states([5, 1, 4, 2, 8])
    f_lbl = get_font("bold", 28)
    f_val = get_font("bold", 36)

    if stage in {"hook", "problem"}:
        idx = 0
        sub_t = 0.0
    elif stage == "intuition":
        pos = t * (len(states) - 1)
        idx = min(len(states) - 1, int(pos))
        sub_t = pos - idx
    else:
        idx = len(states) - 1
        sub_t = 0.0

    arr, j, j1, sorted_from, is_swapping = states[idx]
    draw.text((96, 354), f"Bubble Sort Trace: {arr}", font=f_lbl, fill=theme.accent)

    bar_w = 110
    gap = 46
    start_x = (1080 - (len(arr) * bar_w + (len(arr) - 1) * gap)) // 2
    base_y = 850
    max_h = 380

    for k, val in enumerate(arr):
        x = start_x + k * (bar_w + gap)
        if is_swapping and k == j:
            x = int(lerp(x, start_x + (j + 1) * (bar_w + gap), ease_out_cubic(sub_t)))
        elif is_swapping and k == j1:
            x = int(lerp(x, start_x + j * (bar_w + gap), ease_out_cubic(sub_t)))

        h = int((val / 8.0) * max_h)
        y0 = base_y - h
        is_sorted = k >= sorted_from
        is_cmp = k in (j, j1)
        fill = theme.success if is_sorted else (theme.warn if is_cmp else theme.accent)
        draw.rounded_rectangle([(x, y0), (x + bar_w, base_y)], radius=16, fill=fill)
        draw.text((x + 42, base_y + 18), str(val), font=f_val, fill=theme.text)

    status = "Sorted: [1, 2, 4, 5, 8]" if sorted_from == 0 else f"Comparing indices [{j}] & [{j1}]"
    draw.text((96, 932), status, font=f_lbl, fill=theme.success if sorted_from == 0 else theme.warn)
