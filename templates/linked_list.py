"""Linked List reversal animation template (prev, curr, nxt pointers)."""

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
        draw.text((130, 885), "In-Place Pointer Flipping  =>  O(n) Time, O(1) Space", font=get_font("bold", 30), fill=theme.success)
        return

    vals = [1, 2, 3, 4]
    f_lbl = get_font("bold", 28)
    f_val = get_font("bold", 42)

    if stage == "hook":
        flipped_count = 0
        curr_idx = 0
        msg = "Reverse links in-place with prev, curr, nxt!"
    elif stage == "problem":
        flipped_count = 0
        curr_idx = 0
        msg = "Start: prev = None, curr = head (1)"
    elif stage == "intuition":
        flipped_count = min(4, int(t * 4.5))
        curr_idx = min(3, flipped_count)
        msg = f"Flipping node {vals[curr_idx]}: curr.next = prev"
    else:
        flipped_count = 4
        curr_idx = -1
        msg = "Reversed: 4 -> 3 -> 2 -> 1 -> None!"

    draw.text((96, 354), "Singly Linked List Nodes", font=f_lbl, fill=theme.accent)

    node_w, node_h = 136, 110
    gap = 92
    start_x = (1080 - (4 * node_w + 3 * gap)) // 2
    cy = 565

    for idx, val in enumerate(vals):
        x0 = start_x + idx * (node_w + gap)
        x1 = x0 + node_w
        is_flipped = idx < flipped_count
        is_curr = idx == curr_idx
        border = theme.success if is_flipped else (theme.warn if is_curr else theme.accent)
        fill = (16, 52, 46) if is_flipped else (theme.accent_dim if is_curr else (26, 34, 54))

        draw.rounded_rectangle([(x0, cy), (x1, cy + node_h)], radius=22, fill=fill, outline=border, width=3)
        draw.text((x0 + 54, cy + 30), str(val), font=f_val, fill=theme.text)

        # Pointer arrows between nodes
        if idx < 3:
            ax0 = x1 + 10
            ax1 = x1 + gap - 10
            ay = cy + node_h // 2
            if idx < flipped_count - 1 or (flipped_count == 4):
                # Reversed arrow pointing left
                draw.line([(ax1, ay), (ax0, ay)], fill=theme.success, width=5)
                draw.polygon([(ax0, ay), (ax0 + 18, ay - 10), (ax0 + 18, ay + 10)], fill=theme.success)
            elif idx == flipped_count - 1 and flipped_count > 0:
                # Broken / transitioning link
                draw.line([(ax0, ay), (ax1, ay)], fill=theme.warn, width=3)
            else:
                # Forward arrow pointing right
                draw.line([(ax0, ay), (ax1, ay)], fill=theme.accent, width=5)
                draw.polygon([(ax1, ay), (ax1 - 18, ay - 10), (ax1 - 18, ay + 10)], fill=theme.accent)

        if idx == curr_idx:
            draw.text((x0 + 26, cy - 44), "curr ↓", font=f_lbl, fill=theme.warn)
        if idx == flipped_count - 1:
            draw.text((x0 + 26, cy + node_h + 16), "prev ↑", font=f_lbl, fill=theme.success)

    draw.rounded_rectangle([(96, 775), (984, 865)], radius=16, fill=(15, 23, 42), outline=theme.card_border, width=2)
    draw.text((126, 804), msg, font=f_lbl, fill=theme.success if flipped_count == 4 else theme.warn)
