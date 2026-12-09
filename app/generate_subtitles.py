"""Synchronized subtitle cue generation (.srt, .ass, and frame-level word cues)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from app.generate_voice import SceneAudioTiming
from app.validate_script import ReelScript


@dataclass(frozen=True)
class SubtitleCue:
    index: int
    start_sec: float
    end_sec: float
    text: str
    words: list[str]


def _format_srt_ts(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    hrs = ms // 3_600_000
    ms %= 3_600_000
    mins = ms // 60_000
    ms %= 60_000
    secs = ms // 1000
    rem = ms % 1000
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{rem:03d}"


def _format_ass_ts(sec: float) -> str:
    cs = int(round(max(0.0, sec) * 100))
    hrs = cs // 360_000
    cs %= 360_000
    mins = cs // 6000
    cs %= 6000
    secs = cs // 100
    rem = cs % 100
    return f"{hrs}:{mins:02d}:{secs:02d}.{rem:02d}"


def _split_into_chunks(text: str, max_words: int = 5) -> list[list[str]]:
    words = text.replace("`", "").split()
    if not words:
        return []
    chunks: list[list[str]] = []
    cur: list[str] = []
    for w in words:
        cur.append(w)
        if len(cur) >= max_words or (len(cur) >= 3 and w.endswith((".", "!", "?", ","))):
            chunks.append(cur)
            cur = []
    if cur:
        if len(cur) == 1 and chunks:
            chunks[-1].extend(cur)
        else:
            chunks.append(cur)
    return chunks


def generate_subtitles(
    script: ReelScript,
    scene_timings: list[SceneAudioTiming],
    out_dir: Path,
) -> tuple[list[SubtitleCue], Path, Path]:
    """Create time-synchronized subtitle cues from actual audio durations and write .srt/.ass."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cues: list[SubtitleCue] = []
    cue_idx = 1

    for scene, timing in zip(script.scenes, scene_timings):
        chunks = _split_into_chunks(scene.narration, max_words=5)
        if not chunks:
            continue

        # Speech spans from start_sec + 0.16s lead pad to speech_end_sec
        speech_start = timing.start_sec + 0.14
        speech_end = max(speech_start + 0.4, timing.speech_end_sec)
        span = speech_end - speech_start

        weights = [max(3, sum(len(w) for w in ch)) for ch in chunks]
        total_w = sum(weights)

        cur_t = speech_start
        for ch, w in zip(chunks, weights):
            dur = span * (w / total_w)
            end_t = min(timing.end_sec - 0.04, cur_t + dur)
            cues.append(
                SubtitleCue(
                    index=cue_idx,
                    start_sec=cur_t,
                    end_sec=max(cur_t + 0.25, end_t),
                    text=" ".join(ch),
                    words=ch,
                )
            )
            cue_idx += 1
            cur_t = end_t

    srt_path = out_dir / "subtitles.srt"
    srt_lines: list[str] = []
    for c in cues:
        srt_lines.append(str(c.index))
        srt_lines.append(f"{_format_srt_ts(c.start_sec)} --> {_format_srt_ts(c.end_sec)}")
        srt_lines.append(c.text)
        srt_lines.append("")
    srt_path.write_text("\n".join(srt_lines), encoding="utf-8")

    ass_path = out_dir / "subtitles.ass"
    ass_header = (
        "[Script Info]\n"
        "ScriptType: v4.00+\n"
        "PlayResX: 1080\n"
        "PlayResY: 1920\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Default,DejaVu Sans,54,&H00FFFFFF,&H0000FFFF,&H00121218,&H96000000,-1,0,0,0,100,100,0,0,1,3,1,2,60,60,260,1\n\n"
        "[Events]\n"
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    ass_events = [
        f"Dialogue: 0,{_format_ass_ts(c.start_sec)},{_format_ass_ts(c.end_sec)},Default,,0,0,0,,{c.text}"
        for c in cues
    ]
    ass_path.write_text(ass_header + "\n".join(ass_events) + "\n", encoding="utf-8")

    return cues, srt_path, ass_path
