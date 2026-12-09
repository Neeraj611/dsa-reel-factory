# Cost, Licensing, and Resource Limitations

This document records every external service, open-source model, software dependency, quota, license, and hardware constraint for **dsa-reel-factory**, verified from official documentation and model cards prior to deployment.

**Core Guarantee:** ₹0 / $0 ongoing cost. No paid APIs, no credit cards, no billing accounts, no trials, no external inference APIs.

---

## 1. Cloud Infrastructure & Hosting

| Component | Purpose | Cost / Tier | Account / Billing Required | Quotas & Limitations | Visibility / Terms |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GitHub** | Git hosting, public repo | ₹0 (GitHub Free) | GitHub account; **no payment method** | Recommended repo size < 10 GB; max single file 100 MB | **Public repository required** for free unlimited Actions. All source code, workflow runs, and artifacts are publicly visible. |
| **GitHub Actions (`ubuntu-latest`)** | Cloud CPU execution | ₹0 (Free & unlimited for public repos) | GitHub account; **no payment method** | **4 vCPUs**, **16 GB RAM**, **14–20 GB free SSD** (expandable via preinstalled-tool cleanup), max **6 hours/job**, up to 20 concurrent jobs | Standard GitHub Terms apply; no crypto/abuse; do not use artifact storage as permanent file hosting. |
| **GitHub Actions Artifacts** | Downloadable MP4, cover, caption, logs | ₹0 (Unmetered for public repos) | Same GitHub account | Max 90 days retention (we configure `retention-days: 7` to minimize footprint) | Artifacts on public repos can be downloaded by anyone viewing the run. |

---

## 2. AI / ML Models (100% Local CPU Inference — No External Inference APIs)

| Model | Role | License | Account / Payment | Download Size | Estimated CPU RAM | Notes & Feasibility Target |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`Qwen/Qwen2.5-1.5B-Instruct-GGUF`** (`qwen2.5-1.5b-instruct-q4_k_m.gguf`) | Structured Hinglish DSA script JSON generation | **Apache-2.0** | None (public Hugging Face Hub); no payment method | ~1.04 GiB (1,117 MB) | ~1.36 GB load / **1.73 GB peak** | **Verified Phase 3 (4 CPU threads):** Loads in 1.18s, generates 687 tokens in 65.66s (10.46 tok/s), valid JSON. |
| **`thewh1teagle/kokoro-onnx` (`hexgrad/Kokoro-82M`)** *(Primary CPU TTS)* | Hinglish (unified `hi` + `en-gb` IPA) voiceover | **Apache-2.0** (`kokoro-onnx` MIT, `espeak-ng` GPL-3.0) | None (GitHub Releases); no payment method | **337.3 MB** (`kokoro-v1.0.onnx` 310.4 MB + `voices-v1.0.bin` 26.9 MB) | ~404 MB load / **933 MB peak** | **Verified Phase 3 (4 CPU threads):** Loads in 1.67s, **0.34x RTF** (14.7s audio in 5.0s); clean Hinglish + technical English. |
| **`Tharshan/indicf5_hindi-english_code_switch`** *(Benchmarked, Not CPU-Viable)* | Hinglish TTS (initial candidate) | **Apache-2.0** (base `ai4bharat/IndicF5` **MIT**) | None (public Hugging Face Hub) | ~1.35 GB (`model.safetensors`) + `vocos-mel-24khz` | ~1.83 GB peak | **Verified Phase 3 (4 CPU threads):** **94.6x RTF** at `nfe_step=32` (157.4s for 1.66s audio) and **34.6x RTF** at `nfe_step=16` (80.2s for 2.31s audio), plus clips start/end words on mixed English/Devanagari. Retained as optional GPU-only path; replaced on CPU by Kokoro-82M ONNX. |

---

## 3. Software, Libraries, and Assets

| Dependency | Purpose | License | Cost / Account | Disk / Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Python 3.11 / 3.12+** | Application runtime | PSF License | ₹0 / None | Preinstalled or setup via `actions/setup-python` |
| **llama-cpp-python** *(or `transformers` + `torch` CPU)* | Local CPU LLM inference | MIT (llama-cpp-python) / Apache-2.0 (transformers) / BSD-3 (PyTorch) | ₹0 / None | CPU-only wheels (`torch` CPU wheel ~200 MB vs CUDA ~2.5 GB — critical to save disk & time) |
| **Pillow** | Frame composition, typography, code panels, cover image | HPND (MIT-CMU style) | ₹0 / None | ~10 MB |
| **Matplotlib** | Algorithm diagrams, charts, data-structure plots | PSF-based | ₹0 / None | ~40 MB |
| **NumPy** | Array math & procedural SFX synthesis | BSD-3-Clause | ₹0 / None | ~20 MB |
| **FFmpeg** | H.264/AAC MP4 encoding, audio mixing, ASS/SRT subtitle burning | LGPL v2.1+ / GPL v2+ (Ubuntu apt package) | ₹0 / None | ~80 MB via `apt-get install ffmpeg` |
| **Open-Source Fonts** (`DejaVu`, `Noto Sans`, `Noto Sans Devanagari`, `JetBrains Mono` / `Liberation Mono`) | Clean UI, Devanagari/Hinglish subtitles, monospace code blocks | SIL OFL 1.1 / Bitstream Vera / Apache-2.0 | ₹0 / None | Installed via `fonts-noto-core`, `fonts-dejavu`, or bundled OFL `.ttf` |
| **Procedural Sound Effects** | Whoosh, pop, highlight chime, transition ticks | Original code-generated WAV (CC0 / MIT) | ₹0 / None | Synthesized locally in Python; zero external stock assets |

---

## 4. Resource Budget on `ubuntu-latest` (4 vCPU, 16 GB RAM, ~14 GB free SSD)

- **Disk Budget:**
  - OS cleanup (optional if needed): frees ~15–25 GB.
  - Python CPU packages (`torch` CPU + `llama-cpp-python` + `transformers` + `pillow` + `matplotlib` + `soundfile` + `librosa`): ~1.5–2.5 GB.
  - LLM weights (`Q4_K_M` GGUF): ~1.0 GB.
  - TTS weights (`IndicF5` or fallback): ~1.5–2.0 GB.
  - Intermediate frames + WAV + final MP4: ~0.5–1.0 GB (cleaned after encoding).
  - **Total Peak Disk:** ~4.5–6.5 GB (fits comfortably inside 14 GB free SSD).
- **RAM Budget:**
  - Sequential execution (Load LLM → generate script → unload LLM → Load TTS → generate audio → unload TTS → render frames → FFmpeg).
  - Peak RAM stays under **4–6 GB**, well within the **16 GB** limit.
- **Estimated Cloud Runtime (Target):**
  - Dependency & model download (cached with `actions/cache` where beneficial): 2–5 min cold, <1 min warm.
  - Script generation (CPU): ~15–60 sec.
  - Voice generation (CPU): **To be measured in Phase 3** (critical bottleneck check).
  - Visuals + FFmpeg render (45s @ 30fps = 1350 frames @ 1080×1920): ~30–120 sec.
