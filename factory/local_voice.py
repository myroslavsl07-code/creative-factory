"""Free voice-over on local models: Piper speaks, Whisper listens back.

Piper's Ukrainian voice knows lowercase Cyrillic and punctuation only, so every word is first
made speakable: numbers become words («1299» → «одна тисяча двісті…»), Latin is transliterated
(«NeckRelax» → «некрелакс»). Captions still show the ORIGINAL script words.

This Piper model returns no alignments, so timings are built like this: each beat is synthesised
on its own and its edge silence trimmed — beat boundaries are therefore exact — and inside a beat
the original words share the speech time in proportion to how long they are when spoken.

Whisper is the check, not the clock: it transcribes the finished track and the similarity with
the script says whether the voice is intelligible (QA check `voice_intelligible`).
"""
from __future__ import annotations

import io
import os
import re
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from num2words import num2words

from .common import ROOT
from .voice import _timeline, _voice_spans, retime_to_captions, spoken_words

LATIN = {"a": "а", "b": "б", "c": "к", "d": "д", "e": "е", "f": "ф", "g": "г", "h": "х", "i": "і",
         "j": "дж", "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "q": "к", "r": "р",
         "s": "с", "t": "т", "u": "у", "v": "в", "w": "в", "x": "кс", "y": "і", "z": "з"}
DIGRAPHS = {"sh": "ш", "ch": "ч", "zh": "ж", "kh": "х", "ck": "к", "ph": "ф", "th": "т", "oo": "у", "ee": "і"}
# How abbreviations are said aloud. Checked before transliteration (letter-by-letter «AI» → «аі»).
LEXICON = {"ai": "ей-ай", "api": "ей-пі-ай", "ui": "ю-ай", "ux": "ю-ікс", "it": "ай-ті", "pov": "пов"}
ALLOWED = set("абвгґдеєжзиіїйклмнопрстуфхцчшщьюя' ,.!?:;-—")


def models_dir() -> Path:
    load_dotenv(ROOT / ".env", override=True)
    return Path(os.environ.get("VC_MODELS_DIR") or ROOT / "models")   # an empty VC_MODELS_DIR= means ./models


def available(cfg: dict) -> bool:
    return (models_dir() / "piper" / f"{cfg['voice']['local']['model']}.onnx").exists()


def _translit(word: str) -> str:
    w = word.lower()
    for k, v in DIGRAPHS.items():
        w = w.replace(k, v)
    return "".join(LATIN.get(ch, ch) for ch in w)


def speakable(word: str) -> str:
    """One script word → what Piper can pronounce (may become several words)."""
    w = word.replace("ʼ", "'").replace("’", "'").replace("%", " відсотків")
    core = re.sub(r"^\W+|\W+$", "", w)
    if core.lower() in LEXICON:
        return w.replace(core, LEXICON[core.lower()]).lower()
    m = re.fullmatch(r"(\D*?)(\d+(?:[.,]\d+)?)(\D*)", w)
    if m:
        pre, num, post = m.groups()
        spoken = num2words(float(num.replace(",", ".")) if re.search(r"[.,]", num) else int(num), lang="uk")
        w = f"{pre}{spoken}{post}"
    w = _translit(w) if re.search(r"[A-Za-z]", w) else w.lower()
    return "".join(ch for ch in w if ch in ALLOWED or ch.isspace())


@lru_cache(maxsize=2)
def _voice(model: str):
    import warnings
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    from piper_tts import PiperVoice
    return PiperVoice.load(str(models_dir() / "piper" / f"{model}.onnx"))


def _synth(text: str, lc: dict) -> tuple[np.ndarray, int]:
    from piper_tts import SynthesisConfig
    voice = _voice(lc["model"])
    speakers = voice.config.speaker_id_map or {}
    syn = SynthesisConfig(speaker_id=speakers.get(lc.get("speaker")), length_scale=lc.get("length_scale", 1.0))
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        voice.synthesize_wav(text, wf, syn)
    buf.seek(0)
    with wave.open(buf, "rb") as wf:
        sr = wf.getframerate()
        pcm = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16)
    return pcm, sr


def _trim(pcm: np.ndarray, sr: int, keep_sec: float = 0.03) -> np.ndarray:
    """Cut edge silence (20 ms RMS below 2% of peak), keeping a few ms so consonants aren't clipped."""
    win = int(sr * 0.02)
    n = len(pcm) // win
    if n == 0:
        return pcm
    rms = np.sqrt((pcm[: n * win].astype(np.float32).reshape(n, win) ** 2).mean(axis=1))
    loud = np.where(rms > rms.max() * 0.02)[0]
    if not len(loud):
        return pcm
    keep = int(sr * keep_sec)
    return pcm[max(loud[0] * win - keep, 0): min((loud[-1] + 1) * win + keep, len(pcm))]


def synthesize(beats: list[dict], out_dir: Path, cfg: dict) -> dict:
    from . import loudness
    lc = cfg["voice"]["local"]
    text, spans = _voice_spans(beats)          # the spoken spelling; captions are re-timed below
    starts, ends = [0.0] * len(text), [0.0] * len(text)
    chunks, t, sr = [], 0.0, 22050
    for k, (s, e) in enumerate(spans):
        words = list(re.finditer(r"\S+", text[s:e]))
        spoken = [speakable(m.group()) for m in words]
        pcm, sr = _synth(" ".join(spoken), lc)
        pcm = _trim(pcm, sr)
        # every scene at the same level; a scene marked `voice_level: whisper` stays quieter by its offset
        even = loudness.leveled(loudness.cleaned(pcm.astype(np.float32) / 32768, sr), sr, lc.get("level_db") or loudness.TARGET_DB,
                                loudness.offset_of(beats[k].get("voice_level")))
        pcm = (np.clip(even, -1, 1) * 32767).astype(np.int16)
        dur = len(pcm) / sr
        # Spread the beat's speech over its words by spoken length (+ a short pause per gap).
        weights = [max(len(sp), 1) + 1.5 for sp in spoken]
        unit = dur / sum(weights)
        cursor = t
        for m, wgt in zip(words, weights):
            w_dur = wgt * unit
            a, b = s + m.start(), s + m.end()
            for i in range(a, b):
                frac0, frac1 = (i - a) / (b - a), (i - a + 1) / (b - a)
                starts[i] = cursor + frac0 * (w_dur - 1.5 * unit)
                ends[i] = cursor + frac1 * (w_dur - 1.5 * unit)
            cursor += w_dur
        chunks.append(pcm)
        t += dur
        if k < len(beats) - 1:
            gap = lc.get("beat_gap_sec", 0.24)
            chunks.append(np.zeros(int(sr * gap), dtype=np.int16))
            sp_i = e  # the space between beats sits in the pause
            if sp_i < len(text):
                starts[sp_i], ends[sp_i] = t, t + gap
            t += gap
    # Spaces inside beats take the time between their neighbours.
    for i, ch in enumerate(text):
        if ch == " " and ends[i] == 0.0 and 0 < i < len(text) - 1:
            starts[i], ends[i] = ends[i - 1], starts[i + 1]
    audio = Path(out_dir) / "voice.wav"
    with wave.open(str(audio), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(np.concatenate(chunks).tobytes())
    spoken_text = " ".join(speakable(w) for w in text.split())
    said = spoken_words(beats, text, spans, starts, ends)
    ctext, cspans, starts, ends = retime_to_captions(beats, text, spans, starts, ends)
    return {"audio": audio.name, "mode": "local", "chars": len(text), "spoken_text": spoken_text, **({"spoken": said} if said else {}),
            **_timeline(ctext, cspans, starts, ends, t)}


# --- Whisper as a listener ----------------------------------------------------------------------

@lru_cache(maxsize=1)
def _whisper(size: str):
    from faster_whisper import WhisperModel
    return WhisperModel(size, device="cpu", compute_type="int8", download_root=str(models_dir() / "whisper"))


def _load_16k(path: Path) -> np.ndarray:
    # Decoded here rather than by faster-whisper: its loader passes an argument newer PyAV rejects.
    import av
    with av.open(str(path)) as c:
        r = av.AudioResampler(format="s16", layout="mono", rate=16000)
        parts = [g.to_ndarray().reshape(-1) for f in c.decode(audio=0) for g in r.resample(f)]
    return np.concatenate(parts).astype(np.float32) / 32768.0




def listen(audio_path: Path, expected: str, cfg: dict, language: str = "uk") -> dict:
    segs, _ = _whisper(cfg["voice"]["whisper_model"]).transcribe(_load_16k(audio_path), language=language)
    heard = " ".join(s.text.strip() for s in segs)
    heard_spoken = " ".join(speakable(w) for w in heard.split())  # «1299» heard as digits → words
    from .translit import word_score         # strict, word-level; Latin/digits normalised
    ratio = word_score(expected, heard_spoken)
    return {"heard": heard, "similarity": round(ratio, 3)}
