"""Studio-grade 2x vector Recursion & Call Stack animation template."""

from __future__ import annotations

from PIL import Image, ImageDraw

from app.validate_script import ReelScript, SceneSpec
from templates.base import (
    CARD_X0,
    CARD_Y0,
    ThemePalette,
    composite_card_2x,
    draw_glow_box_2x,
    ease_out_back,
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
        draw.text((CARD_X0 + 80, CARD_Y0 + 574), "4 Stack Frames  =>  Time: O(n), Space: O(n)", font=get_font("bold", 32), fill=theme.accent)
        return

    layer, d2 = new_card_layer_2x()
    f_lbl = get_font("bold", 52)
    f_mono = get_font("mono", 56)

    frames_all = [
        ("factorial(4)", "4 * fact(3)", "24"),
        ("factorial(3)", "3 * fact(2)", "6"),
        ("factorial(2)", "2 * fact(1)", "2"),
        ("factorial(1)", "base case -> 1", "1"),
    ]

    if stage == "hook":
        depth, show_ret = 4, False
        msg = "Call Stack grows down, then unwinds up!"
    elif stage == "problem":
        depth = max(1, min(4, int(t * 4.5) + 1))
        show_ret = False
        msg = "Pushing recursive calls onto Call Stack..."
    elif stage == "intuition":
        depth = 4
        show_ret = t > 0.55
        msg = "Base case n<=1 returns 1!" if not show_ret else "Unwinding stack frames..."
    else:
        depth, show_ret = 4, True
        msg = "Final Return: 4 * 6 = 24!"

    d2.text((88, 64), "CALL STACK (Top grows downward)", font=f_lbl, fill=(*theme.accent, 255))

    card_x0, card_x1 = 128, 1824
    y = 200
    frame_h = 192
    gap = 40

    for i in range(depth):
        call_txt, expr_txt, ret_val = frames_all[i]
        is_base = i == 3
        is_top = i == depth - 1
        pop = ease_out_back(min(1.0, max(0.0, (t - i * 0.12) / 0.3))) if stage == "problem" else 1.0
        slide = int((1.0 - pop) * 40)
        border = theme.success if (show_ret or is_base) else (theme.warn if is_top else theme.accent)
        bg = (16, 62, 54, 240) if show_ret else ((*theme.accent_dim, 240) if is_base else (24, 34, 56, 235))

        draw_glow_box_2x(d2, card_x0, y + slide, card_x1, y + frame_h + slide, radius=30, fill=bg, border=border, border_w=6, glow=(is_top or show_ret))
        d2.text((card_x0 + 52, y + 60 + slide), call_txt, font=f_mono, fill=(*theme.text, 255))
        d2.text((card_x0 + 660, y + 60 + slide), expr_txt, font=f_mono, fill=(*theme.muted, 255))
        if show_ret or is_base:
            d2.text((card_x0 + 1320, y + 60 + slide), f"=> {ret_val}", font=f_mono, fill=(*theme.success, 255))
        y += frame_h + gap

    d2.text((88, 1246), msg, font=f_lbl, fill=(*(theme.success if show_ret else theme.warn), 255))
    composite_card_2x(img, layer)
