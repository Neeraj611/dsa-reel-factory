# DSA Reel Factory (₹0 Automated Cloud Pipeline)

An automated, **₹0 ongoing cost**, 100% open-source pipeline that turns a single prompt (e.g., *"Explain Two Sum using HashMap in simple Hinglish. Make it engaging for beginners. Duration 45 seconds."*) into a vertical **1080×1920 (9:16), 30 FPS H.264/AAC MP4** Instagram Reel—running completely in the cloud on GitHub Actions even when your laptop is switched off.

## Features

1. **Local CPU Script Engine (`Qwen/Qwen2.5-1.5B-Instruct-GGUF`, `Q4_K_M`, Apache-2.0)** — Generates structured Hinglish JSON scripts (hook, scenes, visual cues, complexity, CTA, caption) on standard 4-vCPU runners (~1.7 GB peak RAM).
2. **Technical Accuracy Validator (`app/validate_script.py`)** — Compiles and runs candidate Python implementations in an isolated sandbox against executable test cases (`[2, 7, 11, 15], 9 -> [0, 1]`, etc.), checks Big-O time/space complexity, and verifies unique scene narration before rendering. Stops immediately if validation fails.
3. **Studio Hinglish Voiceover (`kokoro-onnx` `Kokoro-82M`, Apache-2.0)** — Blends Kokoro's flagship voices (`studio_male`: `bm_george`+`hm_omega`, `energetic_male`: `am_onyx`+`hm_omega`, `warm_female`: `af_heart`+`hf_alpha`) with a Romanized-Hinglish → Devanagari+English normalizer, unified `hi` + `en-gb`/`en-us` IPA prosody (`0.34x RTF`), broadcast EQ/compression mastering, and procedurally synthesized transition SFX (`whoosh`, `pop`, `chime`).
4. **7 Algorithm-Specific Animation Templates (`templates/`)** — Dark-mode 1080×1920 step-accurate visuals with syntax-highlighted Python code panels, animated pointers/buckets/stacks/nodes, and Matplotlib Big-O complexity charts:
   - `hashmap.py` (Two Sum, Frequency Map)
   - `arrays.py` (Kadane's Maximum Subarray)
   - `binary_search.py` (Sorted Array Binary Search)
   - `sorting.py` (Bubble Sort Swaps)
   - `recursion.py` (Factorial Call Stack)
   - `linked_list.py` (In-place Linked List Reversal)
   - `stack_queue.py` (Valid Parentheses LIFO Stack)
5. **Synchronized Subtitles, Cover & Caption** — Audio-aligned `.srt` and `.ass` files, burned-in karaoke-highlighted subtitles, `1080×1920` `cover.png`, and `caption.txt`.
6. **FFmpeg Render & QA Verification** — Pipes raw RGB24 frames directly to FFmpeg (`libx264` + `aac`) and validates resolution, aspect ratio (9:16), FPS, audio stream presence, and duration.

## Cloud Usage (GitHub Actions — ₹0, Laptop Off)

1. Open the **Actions** tab of this public repository (`Neeraj611/dsa-reel-factory`).
2. Select **Generate DSA Reel** on the left.
3. Click **Run workflow** and enter:
   - `prompt`: e.g. `Explain Two Sum using HashMap in simple Hinglish. Make it engaging for beginners. Duration 45 seconds.`
   - `duration`: `30` or `45`
   - `language_style`: `hinglish` or `english`
   - `visual_theme`: `dark_neon`, `midnight_code`, or `dracula`
   - `voice`: `studio_male`, `energetic_male`, or `warm_female`
4. Click **Run workflow**. You can close your laptop; GitHub's free `ubuntu-latest` runner executes the pipeline and uploads `dsa-reel-deliverables` (`reel.mp4`, `cover.png`, `caption.txt`, `script.json`, `subtitles.srt`, `subtitles.ass`, `generation.log`) with 7-day retention.

## Local Setup & CLI Usage

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu -r requirements.txt

# Run full pipeline (auto-downloads open-source Qwen & Kokoro weights into models/)
python -m app.main --prompt "Explain Two Sum using HashMap in simple Hinglish. Duration 45 seconds."

# Fast test without LLM (uses deterministic grounded script blueprint)
python -m app.main --prompt "Explain Binary Search in Hinglish 25s" --no-llm
```

## Automated QA Tests

```bash
pytest -v tests/test_core.py tests/test_e2e_twosum.py
```

## Cost & Limitations

See [COST_AND_LIMITATIONS.md](COST_AND_LIMITATIONS.md) for all verified licenses, free-tier quotas, CPU benchmarks (including why `IndicF5` was benchmarked at 35x–95x RTF on CPU and replaced by `Kokoro-82M ONNX` at 0.34x RTF), and resource limits.
