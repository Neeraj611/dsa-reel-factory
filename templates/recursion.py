"""Recursion & Call Stack animation template (Factorial)."""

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
        draw.text((130, 885), "4 Stack Frames  =>  Time: O(n), Space: O(n)", font=get_font("bold", 32), fill=theme.accent)
        return

    f_lbl = get_font("bold", 28)
    f_mono = get_font("mono", 30)

    frames_all = [
        ("factorial(4)", "4 * fact(3)", "24"),
        ("factorial(3)", "3 * fact(2)", "6"),
        ("factorial(2)", "2 * fact(1)", "2"),
        ("factorial(1)", "base case -> 1", "1"),
    ]

    if stage == "hook":
        depth = 4
        show_ret = False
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
        depth = 4
        show_ret = True
        msg = "Final Return: 4 * 6 = 24!"

    draw.text((96, 354), "CALL STACK (Top grows downward)", font=f_lbl, fill=theme.accent)

    card_x0, card_x1 = 120, 960
    y = 425
    frame_h = 98
    gap = 20

    for i in range(depth):
        call_txt, expr_txt, ret_val = frames_all[i]
        is_base = i == 3
        is_top = i == depth - 1
        border = theme.success if (show_ret or is_base) else (theme.warn if is_top else theme.accent)
        bg = (16, 52, 46) if show_ret else (theme.accent_dim if is_base else (24, 32, 52))

        draw.rounded_rectangle([(card_x0, y), (card_x1, y + frame_h)], radius=16, fill=bg, outline=border, width=3)
        draw.text((card_x0 + 28, y + 30), call_txt, font=f_mono, fill=theme.text)
        draw.text((card_x0 + 340, y + 30), expr_txt, font=f_mono, fill=theme.muted)
        if show_ret or is_base:
            draw.text((card_x0 + 680, y + 30), f"=> {ret_val}", font=f_mono, fill=theme.success)
        y += frame_h + gap

    draw.text((96, 932), msg, font=f_lbl, fill=theme.success if show_ret else theme.warn)
