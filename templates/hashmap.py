"""HashMap animation template (Two Sum & Frequency Lookup)."""

from __future__ import annotations

from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates.base import (
    ThemePalette,
    ease_out_cubic,
    get_font,
    lerp,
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
    """Draw step-accurate Two Sum HashMap animation inside the main card (y=320..1020)."""
    stage = scene.visual_stage.lower()

    if stage == "complexity":
        chart = render_complexity_chart(script.complexity.time, theme_name="dark_neon")
        chart_resized = chart.resize((880, 490))
        img.paste(chart_resized, (100, 355))
        f_note = get_font("bold", 34)
        draw.text((130, 885), "HashMap Lookup = O(1) avg  |  1 Pass = O(n)", font=f_note, fill=theme.success)
        return

    nums = [2, 7, 11, 15]
    target = 9

    f_lbl = get_font("bold", 28)
    f_val = get_font("bold", 46)
    f_idx = get_font("mono", 24)
    f_kv = get_font("mono", 30)

    # Top row: Array label + Target badge
    draw.text((96, 352), "nums =", font=f_lbl, fill=theme.muted)
    draw.rounded_rectangle([(690, 344), (968, 404)], radius=18, fill=theme.accent_dim, outline=theme.accent, width=2)
    draw.text((726, 358), f"target = {target}", font=f_lbl, fill=theme.accent)

    # Array boxes (4 items centered across card)
    box_w, box_h = 152, 118
    gap = 36
    start_x = (1080 - (4 * box_w + 3 * gap)) // 2
    box_y = 435

    # Determine active animation state from stage & scene progress t
    active_i = -1
    map_entries: list[tuple[int, int]] = []
    comp_text = ""
    status_text = ""
    status_color = theme.accent
    matched_indices: set[int] = set()

    if stage == "hook":
        # Smooth sequential scan intro
        active_i = int(t * 3.99) % 4
        status_text = "Brute force O(n^2) vs HashMap O(n)"
    elif stage == "problem":
        matched_indices = {0, 1}
        comp_text = "nums[0] + nums[1] = 2 + 7 = 9"
        status_text = "Goal: Return indices [0, 1]"
        status_color = theme.success
    elif stage == "intuition":
        if t < 0.55:
            active_i = 0
            comp_text = "i=0: comp = 9 - 2 = 7  (not in map)"
            status_text = "Store seen[2] = 0 in HashMap"
            if t > 0.25:
                map_entries = [(2, 0)]
        else:
            active_i = 1
            map_entries = [(2, 0)]
            comp_text = "i=1: comp = 9 - 7 = 2  (FOUND in map!)"
            status_text = "seen[2] == 0  =>  Pair found!"
            status_color = theme.success
            matched_indices = {0, 1}
    else:  # code / step
        active_i = 1
        map_entries = [(2, 0)]
        matched_indices = {0, 1}
        comp_text = "if comp in seen: return [seen[2], 1]"
        status_text = "Output: [0, 1]  (Verified!)"
        status_color = theme.success

    # Draw Array Boxes
    for idx, val in enumerate(nums):
        x0 = start_x + idx * (box_w + gap)
        x1 = x0 + box_w
        y0, y1 = box_y, box_y + box_h

        is_match = idx in matched_indices
        is_cur = idx == active_i

        fill = (16, 62, 54) if is_match else (theme.accent_dim if is_cur else (26, 34, 54))
        border = theme.success if is_match else (theme.warn if is_cur else theme.card_border)
        bw = 4 if (is_match or is_cur) else 2

        draw.rounded_rectangle([(x0, y0), (x1, y1)], radius=18, fill=fill, outline=border, width=bw)
        val_str = str(val)
        vb = draw.textbbox((0, 0), val_str, font=f_val)
        draw.text((x0 + (box_w - (vb[2] - vb[0])) // 2, y0 + 26), val_str, font=f_val, fill=theme.text)
        draw.text((x0 + 58, y1 + 10), f"[{idx}]", font=f_idx, fill=theme.muted)

    # Smooth animated pointer arrow above active_i
    if active_i >= 0:
        px = start_x + active_i * (box_w + gap) + box_w // 2
        if stage == "intuition" and t >= 0.55:
            p_lerp = ease_out_cubic(min(1.0, (t - 0.55) / 0.25))
            x_prev = start_x + 0 * (box_w + gap) + box_w // 2
            px = int(lerp(x_prev, px, p_lerp))
        draw.text((px - 18, box_y - 42), "i ↓", font=f_lbl, fill=theme.warn)

    # Complement Equation Banner
    if comp_text:
        draw.rounded_rectangle([(96, 610), (984, 676)], radius=14, fill=(15, 23, 42), outline=theme.card_border, width=2)
        draw.text((124, 628), comp_text, font=f_kv, fill=theme.warn)

    # HashMap Bucket Container
    draw.text((96, 706), "HashMap  seen = { value : index }", font=f_lbl, fill=theme.accent)
    draw.rounded_rectangle([(96, 750), (984, 900)], radius=20, fill=(15, 23, 42), outline=theme.accent, width=2)

    if not map_entries:
        draw.text((430, 808), "{  empty  }", font=f_kv, fill=theme.muted)
    else:
        entry_x = 134
        for k, v in map_entries:
            is_hit = (k == 2 and 0 in matched_indices and stage in {"intuition", "code", "step"})
            col = theme.success if is_hit else theme.accent
            bg = (16, 62, 54) if is_hit else theme.accent_dim
            draw.rounded_rectangle([(entry_x, 778), (entry_x + 250, 870)], radius=16, fill=bg, outline=col, width=3)
            draw.text((entry_x + 36, 806), f"{k}  →  idx {v}", font=f_kv, fill=theme.text)
            entry_x += 276

    # Status Pill
    if status_text:
        draw.text((96, 938), status_text, font=f_lbl, fill=status_color)
