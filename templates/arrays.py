"""Arrays / Kadane's Maximum Subarray animation template."""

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
        draw.text((140, 885), "Single O(n) Scan  |  O(1) Extra Space", font=get_font("bold", 34), fill=theme.success)
        return

    nums = [-2, 1, -3, 4, -1, 2, 1, -5, 4]
    f_lbl = get_font("bold", 28)
    f_val = get_font("bold", 34)
    f_mono = get_font("mono", 28)

    draw.text((96, 354), "Kadane's Sliding Window Trace", font=f_lbl, fill=theme.accent)

    # Precomputed Kadane steps: (cur_idx, win_start, win_end, curr_sum, best_sum)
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
        step_idx = int(t * 4) % len(steps)
    elif stage == "problem":
        step_idx = 0
    elif stage == "intuition":
        step_idx = min(6, int(t * 7))
    else:
        step_idx = 6  # Winning window [4, -1, 2, 1] => 6

    cur_i, w_s, w_e, c_sum, b_sum = steps[step_idx]
    if stage in {"code", "step"}:
        w_s, w_e = 3, 6

    box_w, box_h = 92, 108
    gap = 10
    start_x = (1080 - (len(nums) * box_w + (len(nums) - 1) * gap)) // 2
    box_y = 450

    # Highlight winning/active window frame
    fx0 = start_x + w_s * (box_w + gap) - 8
    fx1 = start_x + w_e * (box_w + gap) + box_w + 8
    draw.rounded_rectangle([(fx0, box_y - 12), (fx1, box_y + box_h + 12)], radius=18, outline=theme.success, width=3)

    for idx, val in enumerate(nums):
        x0 = start_x + idx * (box_w + gap)
        x1 = x0 + box_w
        in_win = w_s <= idx <= w_e
        is_cur = idx == cur_i
        fill = (16, 62, 54) if in_win else (26, 34, 54)
        border = theme.warn if is_cur else (theme.success if in_win else theme.card_border)
        draw.rounded_rectangle([(x0, box_y), (x1, box_y + box_h)], radius=14, fill=fill, outline=border, width=3 if is_cur else 2)
        s = str(val)
        vb = draw.textbbox((0, 0), s, font=f_val)
        draw.text((x0 + (box_w - (vb[2] - vb[0])) // 2, box_y + 32), s, font=f_val, fill=theme.text)

    # Sum Metrics Cards
    draw.rounded_rectangle([(96, 640), (510, 790)], radius=20, fill=(15, 23, 42), outline=theme.warn, width=2)
    draw.text((130, 666), "curr_sum", font=f_lbl, fill=theme.muted)
    draw.text((130, 718), str(c_sum), font=get_font("bold", 54), fill=theme.warn)

    draw.rounded_rectangle([(550, 640), (984, 790)], radius=20, fill=(16, 52, 46), outline=theme.success, width=3)
    draw.text((584, 666), "best_sum", font=f_lbl, fill=theme.muted)
    draw.text((584, 718), str(b_sum), font=get_font("bold", 54), fill=theme.success)

    draw.text((96, 845), "Best Subarray: [4, -1, 2, 1]  =>  Sum = 6", font=f_mono, fill=theme.text)
    draw.text((96, 910), "Negative prefix? Drop & restart at nums[i]!", font=f_lbl, fill=theme.accent)
