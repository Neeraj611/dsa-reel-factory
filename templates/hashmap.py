"""Studio-grade 2x vector HashMap animation template (Two Sum & Frequency Lookup)."""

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
    ease_in_out_cubic,
    ease_out_back,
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
    """Draw 2x anti-aliased, physics-eased Two Sum HashMap animation."""
    stage = scene.visual_stage.lower()

    if stage == "complexity":
        chart = render_complexity_chart(script.complexity.time)
        enter = ease_out_cubic(min(1.0, t / 0.25))
        y_off = int((1.0 - enter) * 28)
        img.paste(chart.resize((888, 494)), (CARD_X0 + 44, CARD_Y0 + 34 + y_off))
        f_note = get_font("bold", 33)
        draw.text(
            (CARD_X0 + 80, CARD_Y0 + 574),
            "HashMap Lookup = O(1) avg   |   1 Pass = O(n)",
            font=f_note,
            fill=theme.success,
        )
        return

    layer, d2 = new_card_layer_2x()
    nums = [2, 7, 11, 15]
    target = 9

    f_lbl = get_font("bold", 52)
    f_val = get_font("bold", 92)
    f_idx = get_font("mono", 44)
    f_kv = get_font("mono", 52)
    f_chip = get_font("bold", 46)

    # Header inside card
    d2.text((88, 64), "nums =", font=f_lbl, fill=(*theme.muted, 255))
    draw_glow_box_2x(
        d2,
        1340,
        46,
        1864,
        158,
        radius=36,
        fill=(*theme.accent_dim, 240),
        border=theme.accent,
        border_w=4,
        glow=(stage == "problem"),
    )
    d2.text((1408, 70), f"target = {target}", font=f_lbl, fill=(*theme.accent, 255))

    box_w, box_h = 300, 216
    gap = 72
    start_x = (1952 - (4 * box_w + 3 * gap)) // 2
    box_y = 250

    pointer_x: float | None = None
    map_settled: list[tuple[int, int]] = []
    flying_chip: tuple[float, float, str] | None = None
    matched_indices: set[int] = set()
    active_idx = -1
    pair_arc_progress = 0.0
    match_arc_progress = 0.0
    comp_text = ""
    status_text = ""
    status_col = theme.accent

    box_centers_x = [start_x + k * (box_w + gap) + box_w / 2 for k in range(4)]

    # HashMap sits directly below Array (y=624..950) so arcs & flying chips travel across clean open space!
    hm_y0, hm_y1 = 640, 956
    bucket_x0, bucket_y0, bucket_x1, bucket_y1 = 152, 702, 636, 894
    bucket_cx = (bucket_x0 + bucket_x1) / 2
    bucket_cy = (bucket_y0 + bucket_y1) / 2

    if stage == "hook":
        scan = (t * 2.2) % 4.0
        idx_f = min(3.0, scan)
        lo = int(idx_f)
        hi = min(3, lo + 1)
        pointer_x = lerp(box_centers_x[lo], box_centers_x[hi], ease_in_out_cubic(idx_f - lo))
        active_idx = round(idx_f)
        comp_text = "Brute Force O(n^2)  -->  HashMap O(n)"
        status_text = "Find two indices that sum to 9 in 1 pass!"
    elif stage == "problem":
        matched_indices = {0, 1}
        pair_arc_progress = ease_out_cubic(min(1.0, t / 0.55))
        comp_text = "nums[0] + nums[1]  =  2 + 7  =  9"
        status_text = "Target Match: Return indices [0, 1]"
        status_col = theme.success
    elif stage == "intuition":
        if t < 0.48:
            local = t / 0.48
            active_idx = 0
            pointer_x = box_centers_x[0]
            comp_text = "i=0:  comp = 9 - 2 = 7   (not in map)"
            status_text = "Insert seen[2] = 0 into HashMap"
            status_col = theme.warn
            if local > 0.32:
                fly_t = ease_in_out_cubic((local - 0.32) / 0.68)
                if fly_t <= 0.94:
                    src = (box_centers_x[0], box_y + box_h)
                    cx = lerp(src[0], bucket_cx, fly_t)
                    cy = lerp(src[1], bucket_cy, fly_t) - 65.0 * (4 * fly_t * (1 - fly_t))
                    flying_chip = (cx, cy, "2 -> idx 0")
                else:
                    map_settled = [(2, 0)]
        else:
            local = (t - 0.48) / 0.52
            glide = ease_in_out_cubic(min(1.0, local / 0.30))
            pointer_x = lerp(box_centers_x[0], box_centers_x[1], glide)
            active_idx = 1 if glide > 0.5 else 0
            map_settled = [(2, 0)]
            if local < 0.30:
                comp_text = "Moving to i=1 (num = 7)..."
                status_text = "Check complement = 9 - 7 = 2"
            else:
                comp_text = "i=1:  comp = 9 - 7 = 2   (FOUND!)"
                status_text = "seen[2] == 0   =>   Return [0, 1]!"
                status_col = theme.success
                matched_indices = {0, 1}
                match_arc_progress = ease_out_cubic((local - 0.30) / 0.45)
    else:  # code / step
        active_idx = 1
        pointer_x = box_centers_x[1]
        map_settled = [(2, 0)]
        matched_indices = {0, 1}
        match_arc_progress = 1.0
        comp_text = "if comp in seen:  return [seen[2], 1]"
        status_text = "Output: [0, 1]   (Verified O(n)!)"
        status_col = theme.success

    # Draw Array Boxes
    for idx, val in enumerate(nums):
        pop_t = 1.0
        if stage == "hook":
            pop_t = ease_out_back(min(1.0, max(0.0, (t - idx * 0.08) / 0.28)))
        lift = -18 if idx in matched_indices and stage == "problem" else 0
        scale = lerp(0.72, 1.0, pop_t)
        w, h = box_w * scale, box_h * scale
        cx = box_centers_x[idx]
        cy = box_y + box_h / 2 + lift
        x0, y0, x1, y1 = cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2

        is_match = idx in matched_indices
        is_cur = idx == active_idx

        fill = (16, 66, 56, 245) if is_match else ((*theme.accent_dim, 245) if is_cur else (24, 34, 56, 240))
        border = theme.success if is_match else (theme.warn if is_cur else theme.card_border)
        draw_glow_box_2x(d2, x0, y0, x1, y1, radius=32, fill=fill, border=border, border_w=7 if (is_match or is_cur) else 4, glow=(is_match or is_cur))

        vs = str(val)
        vb = d2.textbbox((0, 0), vs, font=f_val)
        d2.text((cx - (vb[2] - vb[0]) / 2, cy - (vb[3] - vb[1]) / 2 - 12), vs, font=f_val, fill=(*theme.text, 255))
        d2.text((cx - 38, box_y + box_h + 20), f"[{idx}]", font=f_idx, fill=(*theme.muted, 255))

    if pair_arc_progress > 0.05:
        p0 = (box_centers_x[0], box_y - 24)
        p2 = (box_centers_x[1], box_y - 24)
        p1 = ((p0[0] + p2[0]) / 2, box_y - 160)
        draw_bezier_arrow_2x(d2, p0, p1, p2, color=theme.success, width=10, progress=pair_arc_progress, head_size=26)

    if pointer_x is not None:
        draw_vector_pointer_2x(d2, pointer_x, box_y - 14, "i", theme.warn, pointing_down=True)

    # HashMap Bucket Panel (y=640..956)
    d2.text((88, 568), "HashMap   seen = { value : index }", font=f_lbl, fill=(*theme.accent, 255))
    draw_glow_box_2x(d2, 88, hm_y0, 1864, hm_y1, radius=34, fill=(12, 18, 34, 240), border=theme.accent, border_w=4, glow=(match_arc_progress > 0.2))

    if not map_settled and flying_chip is None:
        d2.text((780, 766), "{   empty   }", font=f_kv, fill=(*theme.muted, 255))
    else:
        for k, v in map_settled:
            is_hit = match_arc_progress > 0.2
            col = theme.success if is_hit else theme.accent
            bg = (16, 66, 56, 245) if is_hit else (*theme.accent_dim, 245)
            draw_glow_box_2x(d2, bucket_x0, bucket_y0, bucket_x1, bucket_y1, radius=28, fill=bg, border=col, border_w=6, glow=is_hit)
            d2.text((bucket_x0 + 62, bucket_y0 + 60), f"{k}  ->  idx {v}", font=f_kv, fill=(*theme.text, 255))

    if flying_chip is not None:
        fx, fy, chip_lbl = flying_chip
        draw_glow_box_2x(d2, fx - 170, fy - 58, fx + 170, fy + 58, radius=28, fill=(*theme.accent_dim, 250), border=theme.warn, border_w=5, glow=True)
        d2.text((fx - 128, fy - 28), chip_lbl, font=f_chip, fill=(*theme.text, 255))

    # Clean unobstructed Bezier connector from nums[1]=7 down into HashMap entry (2 -> idx 0)
    if match_arc_progress > 0.05:
        draw_bezier_arrow_2x(
            d2,
            (box_centers_x[1] + 108, box_y + box_h - 10),
            (1240.0, 830.0),
            (bucket_x1 + 14, bucket_cy),
            color=theme.success,
            width=10,
            progress=match_arc_progress,
            head_size=28,
        )

    # Complement Equation Bar BELOW HashMap (y=1010..1136)
    if comp_text:
        draw_glow_box_2x(d2, 88, 1010, 1864, 1136, radius=24, fill=(13, 20, 38, 240), border=theme.card_border, border_w=3)
        d2.text((134, 1040), comp_text, font=f_kv, fill=(*theme.warn, 255))

    if status_text:
        d2.text((88, 1226), status_text, font=f_lbl, fill=(*status_col, 255))

    composite_card_2x(img, layer)
