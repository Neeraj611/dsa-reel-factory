"""Binary Search animation template (L, M, R pointers & halving)."""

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
        draw.text((140, 885), "Search Space Halved Each Step => O(log n)", font=get_font("bold", 34), fill=theme.success)
        return

    nums = [2, 5, 8, 12, 16, 23, 38]
    target = 23
    f_lbl = get_font("bold", 28)
    f_val = get_font("bold", 38)
    f_idx = get_font("mono", 22)

    draw.text((96, 354), "Sorted Array", font=f_lbl, fill=theme.muted)
    draw.rounded_rectangle([(690, 344), (968, 404)], radius=18, fill=theme.accent_dim, outline=theme.accent, width=2)
    draw.text((722, 358), f"target = {target}", font=f_lbl, fill=theme.accent)

    # Trace: step 0 (L=0, R=6, M=3 -> 12 < 23), step 1 (L=4, R=6, M=5 -> 23 == 23!)
    if stage in {"hook", "problem"}:
        left, right, mid = 0, 6, 3
        msg = "Initial range: L=0, R=6, mid=3 (nums[3]=12)"
    elif stage == "intuition":
        if t < 0.5:
            left, right, mid = 0, 6, 3
            msg = "12 < 23  =>  Discard left half! L = mid + 1"
        else:
            left, right, mid = 4, 6, 5
            msg = "New range: L=4, R=6, mid=5 (nums[5]=23!)"
    else:
        left, right, mid = 4, 6, 5
        msg = "nums[5] == 23  =>  Return index 5!"

    box_w, box_h = 114, 118
    gap = 14
    start_x = (1080 - (len(nums) * box_w + (len(nums) - 1) * gap)) // 2
    box_y = 500

    for idx, val in enumerate(nums):
        x0 = start_x + idx * (box_w + gap)
        x1 = x0 + box_w
        active = left <= idx <= right
        is_mid = idx == mid
        is_found = is_mid and val == target

        fill = (16, 62, 54) if is_found else (theme.accent_dim if is_mid else ((26, 34, 54) if active else (16, 20, 32)))
        border = theme.success if is_found else (theme.warn if is_mid else (theme.card_border if active else (30, 38, 56)))
        txt_col = theme.text if active else (75, 85, 99)

        draw.rounded_rectangle([(x0, box_y), (x1, box_y + box_h)], radius=16, fill=fill, outline=border, width=4 if is_mid else 2)
        s = str(val)
        vb = draw.textbbox((0, 0), s, font=f_val)
        draw.text((x0 + (box_w - (vb[2] - vb[0])) // 2, box_y + 34), s, font=f_val, fill=txt_col)
        draw.text((x0 + 40, box_y + box_h + 12), f"[{idx}]", font=f_idx, fill=theme.muted if active else (75, 85, 99))

        # Pointer labels above boxes
        labels = []
        if idx == left:
            labels.append(("L", theme.accent))
        if idx == mid:
            labels.append(("M", theme.warn))
        if idx == right:
            labels.append(("R", theme.danger))
        if labels:
            tag = "/".join(lbl for lbl, _ in labels)
            col = labels[0][1]
            draw.text((x0 + 36, box_y - 44), f"{tag} ↓", font=f_lbl, fill=col)

    draw.rounded_rectangle([(96, 740), (984, 830)], radius=16, fill=(15, 23, 42), outline=theme.accent, width=2)
    draw.text((124, 768), msg, font=f_lbl, fill=theme.success if mid == 5 else theme.warn)
    draw.text((96, 890), "7 elements -> Found in just 2 comparisons!", font=f_lbl, fill=theme.muted)
