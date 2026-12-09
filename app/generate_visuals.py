"""Frame-by-frame visual generator with scene transitions and synced subtitles."""

from __future__ import annotations

from typing import Iterator

from PIL import Image

from app.config import VIDEO_FPS
from app.generate_subtitles import SubtitleCue
from app.generate_voice import SceneAudioTiming
from app.validate_script import ReelScript
from templates.base import (
    create_base_canvas,
    draw_code_panel,
    draw_complexity_footer,
    draw_subtitle_overlay,
    get_theme,
)
from templates.registry import get_template_renderer


def _find_active_cue(cues: list[SubtitleCue], t_sec: float) -> tuple[SubtitleCue | None, int]:
    for cue in cues:
        if cue.start_sec <= t_sec <= cue.end_sec:
            span = max(0.05, cue.end_sec - cue.start_sec)
            rel = (t_sec - cue.start_sec) / span
            word_idx = min(len(cue.words) - 1, max(0, int(rel * len(cue.words))))
            return cue, word_idx
    return None, -1


def iter_reel_frames(
    script: ReelScript,
    scene_timings: list[SceneAudioTiming],
    cues: list[SubtitleCue],
    theme_name: str = "dark_neon",
    fps: int = VIDEO_FPS,
    transition_frames: int = 6,
) -> Iterator[bytes]:
    """Yield raw RGB24 bytes for every frame of the Reel, aligned 1:1 to audio timings."""
    theme = get_theme(theme_name)
    renderer = get_template_renderer(script.template_family)
    total_duration = scene_timings[-1].end_sec if scene_timings else 1.0
    total_scenes = len(script.scenes)

    prev_scene_last_frame: Image.Image | None = None
    global_frame_idx = 0

    for sc_idx, (scene, timing) in enumerate(zip(script.scenes, scene_timings)):
        # Ensure exact frame count matches cumulative audio end timestamp
        target_end_frame = max(global_frame_idx + 1, int(round(timing.end_sec * fps)))
        n_frames = target_end_frame - global_frame_idx

        last_frame_in_scene: Image.Image | None = None
        for local_f in range(n_frames):
            t_sec = (global_frame_idx + local_f) / fps
            t_scene = local_f / max(1, n_frames - 1)
            global_progress = t_sec / max(1e-3, total_duration)

            img, draw = create_base_canvas(
                theme=theme,
                topic_title=script.title,
                scene_heading=scene.on_screen_text,
                global_progress=global_progress,
                scene_idx=sc_idx,
                total_scenes=total_scenes,
            )

            renderer(img, draw, theme, scene, t_scene, script)
            draw_code_panel(draw, theme, script.code_example, scene.highlight_lines)

            cue, active_w = _find_active_cue(cues, t_sec)
            if cue is not None:
                draw_subtitle_overlay(draw, theme, cue.words, active_w)

            draw_complexity_footer(
                draw,
                theme,
                script.complexity.time,
                script.complexity.space,
                emphasize=(scene.visual_stage.lower() == "complexity"),
            )

            # Smooth crossfade on first `transition_frames` frames of scenes > 0
            if prev_scene_last_frame is not None and local_f < transition_frames:
                alpha = (local_f + 1) / (transition_frames + 1)
                out_img = Image.blend(prev_scene_last_frame, img, alpha)
            else:
                out_img = img

            last_frame_in_scene = img
            yield out_img.tobytes()

        prev_scene_last_frame = last_frame_in_scene
        global_frame_idx = target_end_frame
