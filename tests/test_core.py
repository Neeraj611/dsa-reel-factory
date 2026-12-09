"""Automated unit and integration tests for DSA Reel Factory."""

from __future__ import annotations

from pathlib import Path
import pytest
from PIL import Image

from app.config import VIDEO_HEIGHT, VIDEO_WIDTH
from app.generate_caption import generate_caption
from app.generate_cover import generate_cover_image
from app.generate_script import build_fallback_script
from app.generate_subtitles import generate_subtitles
from app.generate_voice import SceneAudioTiming, _expand_math_for_speech, normalize_hinglish_for_tts
from app.prompt_parser import parse_prompt
from app.validate_script import ScriptValidationError, validate_script
from assets.sound_effects.synth_sfx import ensure_sfx_assets
from templates.base import create_base_canvas, get_theme
from templates.registry import TEMPLATE_REGISTRY, get_template_renderer


def test_prompt_parser_two_sum():
    p = parse_prompt("Explain Two Sum using HashMap in simple Hinglish. Duration 45 seconds.")
    assert p.topic_id == "two_sum"
    assert p.template_family == "hashmap"
    assert p.target_duration_sec == 45
    assert p.language_style == "hinglish"


def test_prompt_parser_all_families():
    cases = [
        ("Binary Search on sorted array in 30s", "binary_search"),
        ("Bubble Sort visualization", "sorting"),
        ("Recursion call stack factorial", "recursion"),
        ("Reverse a Linked List", "linked_list"),
        ("Valid Parentheses using Stack", "stack_queue"),
        ("Kadane Maximum Subarray", "arrays"),
    ]
    for prompt, expected_family in cases:
        p = parse_prompt(prompt)
        assert p.template_family == expected_family


def test_validate_script_passes_all_topics():
    for prompt in [
        "Two Sum using HashMap",
        "Binary Search",
        "Bubble Sort",
        "Recursion factorial",
        "Reverse Linked List",
        "Valid Parentheses Stack",
        "Kadane Maximum Subarray",
    ]:
        p = parse_prompt(prompt)
        raw = build_fallback_script(p)
        script, logs = validate_script(raw)
        assert len(logs) >= 3
        assert script.topic_id == p.topic_id


def test_validate_script_rejects_wrong_complexity():
    p = parse_prompt("Two Sum using HashMap")
    raw = build_fallback_script(p)
    raw["complexity"] = {"time": "O(n^2)", "space": "O(n)"}
    with pytest.raises(ScriptValidationError, match="Time complexity mismatch"):
        validate_script(raw)


def test_validate_script_rejects_buggy_code():
    p = parse_prompt("Two Sum using HashMap")
    raw = build_fallback_script(p)
    raw["code_example"] = "def two_sum(nums, target):\n    return [0, 0]\n"
    with pytest.raises(ScriptValidationError, match="Test case"):
        validate_script(raw)


def test_validate_script_rejects_imports():
    p = parse_prompt("Two Sum using HashMap")
    raw = build_fallback_script(p)
    raw["code_example"] = "import os\ndef two_sum(nums, target):\n    return [0, 1]\n"
    with pytest.raises(ScriptValidationError, match="Imports are not permitted"):
        validate_script(raw)


def test_validate_script_rejects_duplicate_scenes():
    p = parse_prompt("Two Sum using HashMap")
    raw = build_fallback_script(p)
    raw["scenes"][1]["narration"] = raw["scenes"][0]["narration"]
    with pytest.raises(ScriptValidationError, match="Duplicate scene narration"):
        validate_script(raw)


def test_hinglish_normalization_preserves_english_terms():
    text = "Guys, aaj hum Two Sum problem HashMap se O(n) mein solve karenge."
    norm = normalize_hinglish_for_tts(text)
    assert "आज" in norm
    assert "हम" in norm
    assert "Two Sum" in norm
    assert "HashMap" in norm
    assert "O of n" in _expand_math_for_speech("O(n)")


def test_sfx_synthesis(tmp_path: Path):
    sfx = ensure_sfx_assets()
    for name in ("whoosh", "pop", "chime"):
        assert sfx[name].exists()
        assert sfx[name].stat().st_size > 1000


def test_all_templates_render_1080x1920():
    theme = get_theme("dark_neon")
    for family in TEMPLATE_REGISTRY:
        p = parse_prompt(f"Explain {family}")
        if family == "hashmap":
            p = parse_prompt("Two Sum using HashMap")
        script, _ = validate_script(build_fallback_script(p))
        renderer = get_template_renderer(family)
        for stage_idx, sc in enumerate(script.scenes):
            img, draw = create_base_canvas(theme, script.title, sc.on_screen_text, 0.5, stage_idx, len(script.scenes))
            renderer(img, draw, theme, sc, 0.5, script)
            assert img.size == (VIDEO_WIDTH, VIDEO_HEIGHT)
            assert img.mode == "RGB"


def test_subtitles_cover_caption(tmp_path: Path):
    p = parse_prompt("Two Sum using HashMap 30 seconds")
    script, _ = validate_script(build_fallback_script(p))
    timings = []
    cur = 0.0
    for sc in script.scenes:
        timings.append(
            SceneAudioTiming(
                scene_id=sc.id,
                start_sec=cur,
                end_sec=cur + sc.duration_sec,
                duration_sec=sc.duration_sec,
                speech_end_sec=cur + sc.duration_sec - 0.2,
                wav_path=tmp_path / f"{sc.id}.wav",
            )
        )
        cur += sc.duration_sec

    cues, srt, ass = generate_subtitles(script, timings, tmp_path)
    assert len(cues) >= len(script.scenes)
    assert srt.exists() and "-->" in srt.read_text(encoding="utf-8")
    assert ass.exists() and "Dialogue:" in ass.read_text(encoding="utf-8")

    cover = generate_cover_image(script, tmp_path)
    assert cover.exists()
    with Image.open(cover) as im:
        assert im.size == (VIDEO_WIDTH, VIDEO_HEIGHT)

    cap = generate_caption(script, tmp_path)
    assert cap.exists() and "O(n)" in cap.read_text(encoding="utf-8")
