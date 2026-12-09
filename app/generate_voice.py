"""Studio-grade Hinglish voiceover engine using blended Kokoro-82M ONNX + broadcast mastering."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

from app.config import AUDIO_SAMPLE_RATE, get_kokoro_paths
from app.validate_script import ReelScript
from assets.sound_effects.synth_sfx import ensure_sfx_assets

# Conversational Romanized Hindi -> Devanagari mapping (technical English terms stay untouched!)
HINGLISH_TO_DEVANAGARI: dict[str, str] = {
    "aaj": "आज",
    "aap": "आप",
    "aapko": "आपको",
    "aapke": "आपके",
    "aage": "आगे",
    "aasan": "आसान",
    "aaya": "आया",
    "aaye": "आए",
    "ab": "अब",
    "agar": "अगर",
    "agle": "अगले",
    "alag": "अलग",
    "apna": "अपना",
    "apne": "अपने",
    "apni": "अपनी",
    "aur": "और",
    "baad": "बाद",
    "baar": "बार",
    "bach": "बच",
    "bada": "बड़ा",
    "badi": "बड़ी",
    "bade": "बड़े",
    "badhao": "बढ़ाओ",
    "badhate": "बढ़ाते",
    "bahut": "बहुत",
    "bajaye": "बजाय",
    "bana": "बना",
    "banaye": "बनाए",
    "banata": "बनाता",
    "banate": "बनाते",
    "bas": "बस",
    "batao": "बताओ",
    "bhai": "भाई",
    "bhi": "भी",
    "bhool": "भूल",
    "bina": "बिना",
    "chahiye": "चाहिए",
    "chala": "चला",
    "chalo": "चलो",
    "chalte": "चलते",
    "chhota": "छोटा",
    "chhoti": "छोटी",
    "chhote": "छोटे",
    "daal": "डाल",
    "daalo": "डालो",
    "de": "दे",
    "dega": "देगा",
    "dekh": "देख",
    "dekho": "देखो",
    "dekhte": "देखते",
    "deta": "देता",
    "dete": "देते",
    "dhundhna": "ढूंढना",
    "do": "दो",
    "dono": "दोनों",
    "doston": "दोस्तों",
    "ek": "एक",
    "gaya": "गया",
    "gayi": "गई",
    "gaye": "गए",
    "ha": "हाँ",
    "haan": "हाँ",
    "hai": "है",
    "hain": "हैं",
    "har": "हर",
    "ho": "हो",
    "hoga": "होगा",
    "hogi": "होगी",
    "hoge": "होंगे",
    "hon": "हों",
    "hota": "होता",
    "hoti": "होती",
    "hote": "होते",
    "hua": "हुआ",
    "hui": "हुई",
    "hum": "हम",
    "humara": "हमारा",
    "humare": "हमारे",
    "humari": "हमारी",
    "hume": "हमें",
    "humein": "हमें",
    "idhar": "इधर",
    "is": "इस",
    "ise": "इसे",
    "iska": "इसका",
    "iski": "इसकी",
    "iske": "इसके",
    "isko": "इसको",
    "isliye": "इसलिए",
    "ja": "जा",
    "jaata": "जाता",
    "jaati": "जाती",
    "jaaye": "जाए",
    "jab": "जब",
    "jada": "ज़्यादा",
    "zyada": "ज़्यादा",
    "jaadu": "जादू",
    "jahan": "जहाँ",
    "jao": "जाओ",
    "jinka": "जिनका",
    "jiski": "जिसकी",
    "jiska": "जिसका",
    "jo": "जो",
    "ka": "का",
    "kaam": "काम",
    "kab": "कब",
    "kaha": "कहा",
    "kahan": "कहाँ",
    "kaise": "कैसे",
    "kam": "कम",
    "kar": "कर",
    "karein": "करें",
    "karenge": "करेंगे",
    "karke": "करके",
    "karna": "करना",
    "karni": "करनी",
    "karne": "करने",
    "karo": "करो",
    "karta": "करता",
    "karti": "करती",
    "karte": "करते",
    "ke": "के",
    "ki": "की",
    "kisi": "किसी",
    "ko": "को",
    "kuch": "कुछ",
    "kya": "क्या",
    "kyunki": "क्योंकि",
    "le": "ले",
    "lekin": "लेकिन",
    "lena": "लेना",
    "liye": "लिए",
    "lo": "लो",
    "main": "मैं",
    "matlab": "मतलब",
    "mat": "मत",
    "mein": "में",
    "mil": "मिल",
    "mila": "मिला",
    "mile": "मिले",
    "milta": "मिलता",
    "milte": "मिलते",
    "na": "न",
    "nahi": "नहीं",
    "naya": "नया",
    "nayi": "नई",
    "naye": "नए",
    "nikal": "निकाल",
    "nikaalein": "निकालें",
    "nikalo": "निकालो",
    "paas": "पास",
    "par": "पर",
    "pe": "पे",
    "peeche": "पीछे",
    "pehle": "पहले",
    "phir": "फिर",
    "pichhla": "पिछला",
    "pichhle": "पिछले",
    "poocha": "पूछा",
    "poora": "पूरा",
    "raha": "रहा",
    "rahi": "रही",
    "rahe": "रहे",
    "raho": "रहो",
    "rakh": "रख",
    "rakho": "रखो",
    "ruk": "रुक",
    "rukte": "रुकते",
    "saath": "साथ",
    "sab": "सब",
    "sabse": "सबसे",
    "sahi": "सही",
    "sakta": "सकता",
    "sakti": "सकती",
    "sakte": "सकते",
    "samajh": "समझ",
    "samjho": "समझो",
    "se": "से",
    "seedha": "सीधा",
    "shuru": "शुरू",
    "sirf": "सिर्फ़",
    "tab": "तब",
    "tak": "तक",
    "taraf": "तरफ़",
    "tarika": "तरीका",
    "tha": "था",
    "thi": "थी",
    "the": "थे",
    "toh": "तो",
    "tum": "तुम",
    "ulta": "उल्टा",
    "upar": "ऊपर",
    "us": "उस",
    "uska": "उसका",
    "uske": "उसके",
    "uski": "उसकी",
    "usmein": "उसमें",
    "waala": "वाला",
    "wala": "वाला",
    "wali": "वाली",
    "wale": "वाले",
    "wahin": "वहीं",
    "warna": "वरना",
    "wo": "वो",
    "woh": "वो",
    "ya": "या",
    "yahan": "यहाँ",
    "yahin": "यहीं",
    "ye": "ये",
    "yeh": "ये",
}

VOICE_PRESETS: dict[str, tuple[list[tuple[str, float]], str]] = {
    "studio_male": ([("bm_george", 0.52), ("hm_omega", 0.48)], "en-gb"),
    "energetic_male": ([("am_onyx", 0.55), ("hm_omega", 0.45)], "en-us"),
    "warm_female": ([("af_heart", 0.55), ("hf_alpha", 0.45)], "en-us"),
}


@dataclass(frozen=True)
class SceneAudioTiming:
    scene_id: str
    start_sec: float
    end_sec: float
    duration_sec: float
    speech_end_sec: float
    wav_path: Path


@dataclass(frozen=True)
class VoiceoverResult:
    full_wav_path: Path
    total_duration_sec: float
    sample_rate: int
    scene_timings: list[SceneAudioTiming]
    engine_used: str


def _expand_math_for_speech(text: str) -> str:
    """Convert code/math notations like O(n), <=, -> into natural spoken words."""
    out = text.replace("`", "")
    out = re.sub(r"\bO\(n\^2\)|O\(n²\)", "O of n squared", out)
    out = re.sub(r"\bO\(log\s*n\)", "O of log n", out, flags=re.IGNORECASE)
    out = re.sub(r"\bO\(n\s*log\s*n\)", "O of n log n", out, flags=re.IGNORECASE)
    out = re.sub(r"\bO\(n\)", "O of n", out)
    out = re.sub(r"\bO\(1\)", "O of 1", out)
    out = out.replace("->", " to ").replace("=>", " gives ")
    out = out.replace("<=", " less than or equal to ").replace(">=", " greater than or equal to ")
    out = out.replace("==", " equals ").replace("!=", " not equals ")
    out = re.sub(r"\[(\d+),\s*(\d+)\]", r"\1 and \2", out)
    return re.sub(r"\s+", " ", out).strip()


def normalize_hinglish_for_tts(text: str) -> str:
    """Convert Romanized Hindi words to Devanagari while preserving English DSA terms."""
    expanded = _expand_math_for_speech(text)
    tokens = re.findall(r"[A-Za-z]+|[\u0900-\u097F]+|[0-9]+|[^\w\s]+|\s+", expanded)
    out_tokens: list[str] = []
    for tok in tokens:
        if tok.isalpha() and tok.isascii():
            mapped = HINGLISH_TO_DEVANAGARI.get(tok.lower())
            out_tokens.append(mapped if mapped else tok)
        else:
            out_tokens.append(tok)
    return "".join(out_tokens)


def hinglish_to_ipa(text: str, vocab: set[str], en_lang: str = "en-gb") -> str:
    """Convert mixed Devanagari + English phrases into natural prosodic Kokoro IPA."""
    import phonemizer

    # Group contiguous Devanagari phrases vs contiguous English phrases for smooth prosody
    parts = re.findall(r"[\u0900-\u097F।,\s]+|[A-Za-z0-9'.,!?;:\-\s]+", text)
    ipa_parts: list[str] = []
    for part in parts:
        part_s = part.strip()
        if not part_s:
            continue
        is_dev = any("\u0900" <= c <= "\u097F" for c in part_s)
        lang = "hi" if is_dev else en_lang
        if is_dev:
            part_s = part_s.replace("।", ".")
        raw = phonemizer.phonemize(part_s, lang, preserve_punctuation=True, with_stress=True)
        # Strip espeak language-switch markers like (en), (hi), (en-gb) before vocab filtering
        raw = re.sub(r"\([a-zA-Z0-9_-]+\)", "", raw)
        cleaned = "".join(ch for ch in raw if ch in vocab).strip()
        if cleaned:
            ipa_parts.append(cleaned)
    joined = " ".join(ipa_parts)
    return re.sub(r"\s+([.,!?])", r"\1", joined)


def master_voice_audio(audio: np.ndarray, sr: int = AUDIO_SAMPLE_RATE) -> np.ndarray:
    """Apply clean broadcast vocal mastering: high-pass + chest warmth + presence + soft limiter."""
    if len(audio) < 64:
        return audio.astype(np.float32)
    x = audio.astype(np.float64)
    sos_hp = butter(2, 75.0, btype="highpass", fs=sr, output="sos")
    x = sosfiltfilt(sos_hp, x)
    sos_pres = butter(2, [2200.0, 5200.0], btype="bandpass", fs=sr, output="sos")
    x = x + 0.16 * sosfiltfilt(sos_pres, x)
    sos_warm = butter(2, [130.0, 280.0], btype="bandpass", fs=sr, output="sos")
    x = x + 0.12 * sosfiltfilt(sos_warm, x)
    rms = float(np.sqrt(np.mean(x ** 2))) + 1e-8
    x = np.tanh((x / (rms * 3.8)) * 0.9) * 0.85
    peak = float(np.max(np.abs(x))) + 1e-8
    return (x * (0.86 / peak)).astype(np.float32)


def _resolve_voice_style(kokoro, voice_name: str) -> tuple[str | np.ndarray, str]:
    if voice_name in VOICE_PRESETS:
        components, en_lang = VOICE_PRESETS[voice_name]
        blend = sum(w * kokoro.get_voice_style(v) for v, w in components)
        return blend, en_lang
    return voice_name, "en-gb"


def _trim_silence(audio: np.ndarray, threshold: float = 0.005, pad_samples: int = 720) -> np.ndarray:
    if len(audio) == 0:
        return audio
    idx = np.where(np.abs(audio) > threshold)[0]
    if len(idx) == 0:
        return audio
    start = max(0, int(idx[0]) - pad_samples)
    end = min(len(audio), int(idx[-1]) + pad_samples)
    return audio[start:end]


def _mix_sfx_at(track: np.ndarray, sfx: np.ndarray, start_sample: int, gain: float = 0.35) -> None:
    if start_sample >= len(track) or start_sample < 0:
        return
    end_sample = min(len(track), start_sample + len(sfx))
    length = end_sample - start_sample
    if length > 0:
        track[start_sample:end_sample] += gain * sfx[:length]


def generate_voiceover(
    script: ReelScript,
    out_dir: Path,
    voice: str = "studio_male",
    speed: float = 1.05,
    auto_download: bool = True,
) -> VoiceoverResult:
    """Synthesize per-scene Hinglish audio, master voice track, align timings, and mix SFX."""
    from kokoro_onnx import Kokoro

    out_dir.mkdir(parents=True, exist_ok=True)
    scenes_dir = out_dir / "audio_scenes"
    scenes_dir.mkdir(parents=True, exist_ok=True)

    onnx_path, voices_path = get_kokoro_paths(auto_download=auto_download)
    kokoro = Kokoro(str(onnx_path), str(voices_path))
    vocab = set(kokoro.tokenizer.vocab)
    voice_style, en_lang = _resolve_voice_style(kokoro, voice)

    sfx_paths = ensure_sfx_assets(sr=AUDIO_SAMPLE_RATE)
    whoosh_sfx, _ = sf.read(str(sfx_paths["whoosh"]), dtype="float32")
    chime_sfx, _ = sf.read(str(sfx_paths["chime"]), dtype="float32")
    pop_sfx, _ = sf.read(str(sfx_paths["pop"]), dtype="float32")

    sr = AUDIO_SAMPLE_RATE
    lead_pad = int(0.16 * sr)
    tail_pad = int(0.24 * sr)

    scene_timings: list[SceneAudioTiming] = []
    scene_arrays: list[np.ndarray] = []
    cursor_sec = 0.0

    for idx, scene in enumerate(script.scenes):
        tts_source = scene.narration_tts.strip() if scene.narration_tts.strip() else normalize_hinglish_for_tts(scene.narration)
        ipa = hinglish_to_ipa(tts_source, vocab=vocab, en_lang=en_lang)
        if not ipa:
            ipa = hinglish_to_ipa("Code step", vocab=vocab, en_lang=en_lang)

        raw_audio, gen_sr = kokoro.create(ipa, voice=voice_style, speed=speed, is_phonemes=True)
        raw_audio = _trim_silence(np.asarray(raw_audio, dtype=np.float32))

        padded = np.concatenate(
            [
                np.zeros(lead_pad, dtype=np.float32),
                raw_audio,
                np.zeros(tail_pad, dtype=np.float32),
            ]
        )
        speech_end_sec = cursor_sec + (lead_pad + len(raw_audio)) / gen_sr
        dur_sec = len(padded) / gen_sr

        scene_wav = scenes_dir / f"{scene.id}.wav"
        sf.write(str(scene_wav), padded, gen_sr)

        scene_timings.append(
            SceneAudioTiming(
                scene_id=scene.id,
                start_sec=cursor_sec,
                end_sec=cursor_sec + dur_sec,
                duration_sec=dur_sec,
                speech_end_sec=speech_end_sec,
                wav_path=scene_wav,
            )
        )
        scene_arrays.append(padded)
        cursor_sec += dur_sec
        sr = gen_sr

    full_voice = master_voice_audio(np.concatenate(scene_arrays), sr=sr)

    # Layer subtle transition SFX at scene boundaries & final complexity/CTA chime
    mixed = full_voice.copy()
    for idx, timing in enumerate(scene_timings):
        start_sample = int(timing.start_sec * sr)
        if idx == 0:
            _mix_sfx_at(mixed, pop_sfx, start_sample + int(0.02 * sr), gain=0.28)
        elif idx == len(scene_timings) - 1:
            _mix_sfx_at(mixed, chime_sfx, start_sample + int(0.02 * sr), gain=0.32)
        else:
            _mix_sfx_at(mixed, whoosh_sfx, max(0, start_sample - int(0.04 * sr)), gain=0.32)

    mixed = np.clip(mixed, -0.96, 0.96).astype(np.float32)
    full_wav_path = out_dir / "voiceover.wav"
    sf.write(str(full_wav_path), mixed, sr)

    return VoiceoverResult(
        full_wav_path=full_wav_path,
        total_duration_sec=len(mixed) / sr,
        sample_rate=sr,
        scene_timings=scene_timings,
        engine_used=f"kokoro-onnx ({voice}, broadcast-mastered hi+{en_lang} IPA)",
    )
