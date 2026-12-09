"""End-to-end CLI entrypoint for DSA Reel Factory."""

from __future__ import annotations

import argparse
import json
import logging
import sys
import time
from pathlib import Path

from app.config import OUTPUT_DIR, ensure_dirs
from app.generate_caption import generate_caption
from app.generate_cover import generate_cover_image
from app.generate_script import generate_script
from app.generate_subtitles import generate_subtitles
from app.generate_voice import generate_voiceover
from app.prompt_parser import parse_prompt
from app.render_video import render_mp4
from app.validate_script import ScriptValidationError, validate_script


def run_pipeline(
    prompt: str,
    duration: int | None = None,
    language_style: str | None = None,
    visual_theme: str | None = None,
    out_dir: Path | None = None,
    use_llm: bool = True,
    voice: str = "studio_male",
) -> dict[str, str]:
    """Execute the full DSA Reel generation pipeline and return deliverable paths."""
    ensure_dirs()
    t0 = time.perf_counter()

    parsed = parse_prompt(
        prompt=prompt,
        duration_override=duration,
        language_style=language_style,
        visual_theme=visual_theme,
    )

    job_dir = out_dir or (OUTPUT_DIR / parsed.topic_id)
    job_dir.mkdir(parents=True, exist_ok=True)

    log_path = job_dir / "generation.log"
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[logging.FileHandler(log_path, mode="w", encoding="utf-8"), logging.StreamHandler(sys.stdout)],
        force=True,
    )
    log = logging.getLogger("dsa_reel_factory")
    log.info("Parsed prompt -> topic=%s template=%s target=%ss theme=%s", parsed.topic_id, parsed.template_family, parsed.target_duration_sec, parsed.visual_theme)

    # 1. Generate script
    t_step = time.perf_counter()
    raw_script = generate_script(parsed, use_llm=use_llm)
    log.info("Script generated in %.2fs (use_llm=%s)", time.perf_counter() - t_step, use_llm)

    # 2. Validate technical accuracy & executable test cases (FAIL FAST!)
    try:
        script, test_results = validate_script(raw_script)
    except ScriptValidationError as exc:
        (job_dir / "failed_script.json").write_text(json.dumps(raw_script, indent=2, ensure_ascii=False), encoding="utf-8")
        log.error("Technical accuracy validation FAILED: %s", exc)
        raise

    script_path = job_dir / "script.json"
    script_path.write_text(script.model_dump_json(indent=2), encoding="utf-8")
    log.info("Technical validation PASSED: %s", "; ".join(test_results))

    # 3. Generate Hinglish voiceover + procedural SFX
    t_step = time.perf_counter()
    voice_res = generate_voiceover(script, out_dir=job_dir, voice=voice)
    log.info(
        "Voiceover generated in %.2fs -> %.2fs audio via %s",
        time.perf_counter() - t_step,
        voice_res.total_duration_sec,
        voice_res.engine_used,
    )

    # 4. Generate synchronized subtitles
    cues, srt_path, ass_path = generate_subtitles(script, voice_res.scene_timings, out_dir=job_dir)
    log.info("Generated %d subtitle cues (%s, %s)", len(cues), srt_path.name, ass_path.name)

    # 5. Render & validate 1080x1920 MP4
    t_step = time.perf_counter()
    meta = render_mp4(script, voice_res, cues, out_dir=job_dir, theme_name=parsed.visual_theme)
    log.info(
        "Rendered MP4 in %.2fs -> %s (%dx%d @ %.0ffps, %s/%s, %.2fs, %.2f MB)",
        time.perf_counter() - t_step,
        meta.path.name,
        meta.width,
        meta.height,
        meta.fps,
        meta.video_codec,
        meta.audio_codec,
        meta.duration_sec,
        meta.size_bytes / (1024 * 1024),
    )

    # 6. Generate cover image & Instagram caption
    cover_path = generate_cover_image(script, out_dir=job_dir, theme=parsed.visual_theme)
    caption_path = generate_caption(script, out_dir=job_dir)
    log.info("Generated cover (%s) and caption (%s)", cover_path.name, caption_path.name)
    log.info("Total pipeline runtime: %.2fs", time.perf_counter() - t0)

    return {
        "mp4": str(meta.path),
        "cover": str(cover_path),
        "caption": str(caption_path),
        "script": str(script_path),
        "srt": str(srt_path),
        "ass": str(ass_path),
        "voiceover": str(voice_res.full_wav_path),
        "log": str(log_path),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Automated zero-cost DSA Reel Factory")
    parser.add_argument("--prompt", required=True, help="DSA topic prompt")
    parser.add_argument("--duration", type=int, default=None, help="Target duration in seconds (20-60)")
    parser.add_argument("--language", default=None, help="Language style (hinglish or english)")
    parser.add_argument("--theme", default=None, help="Visual theme (dark_neon, midnight_code, dracula)")
    parser.add_argument("--out-dir", default=None, help="Custom output directory")
    parser.add_argument("--voice", default="studio_male", help="Voice preset (studio_male, energetic_male, warm_female)")
    parser.add_argument("--no-llm", action="store_true", help="Skip Qwen LLM and use deterministic script blueprint")
    args = parser.parse_args()

    outputs = run_pipeline(
        prompt=args.prompt,
        duration=args.duration,
        language_style=args.language,
        visual_theme=args.theme,
        out_dir=Path(args.out_dir) if args.out_dir else None,
        use_llm=not args.no_llm,
        voice=args.voice,
    )
    print(json.dumps(outputs, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
