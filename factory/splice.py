"""Re-do one scene of a finished run: `make EP/storyboard.yaml --reuse RUN_DIR --redo 9 --spend`.

Everything the user accepted stays byte-for-byte: the paid voice of every other scene is cut out
of the run's audio, their picture segments (`_work/seg_XX.mp4`) are copied. Only the redone scene
gets a new voice take (one paid ElevenLabs call, neighbours as context) and a new picture
segment. The audio is spliced inside the silences next to the scene (short fades, no click), the
original gaps are kept, and the length change is a whole number of video frames, so every later
scene keeps exactly its old frame count and only moves in time.
"""
from __future__ import annotations

import copy
import subprocess
import wave
from pathlib import Path

import numpy as np

from .common import ffmpeg_exe

SR = 44100
FADE = 0.010          # seconds: fade in/out at each join, inside silence
MAX_PAID_CHARS = 250  # stop before spending if the redone lines are longer than this


def parse_redo(spec: str, scenes: list[dict]) -> list[int]:
    """«9» or «9,10» (1-based scene numbers, as in the sheet) or scene `id:` values -> 0-based indices."""
    out = []
    for tok in [t.strip() for t in spec.split(",") if t.strip()]:
        ids = [i for i, sc in enumerate(scenes) if str(sc.get("id", "")) == tok]
        if ids:
            out.append(ids[0])
        elif tok.isdigit() and 1 <= int(tok) <= len(scenes):
            out.append(int(tok) - 1)
        else:
            raise ValueError(f"--redo {tok!r}: no such scene (1..{len(scenes)} or a scene id)")
    return sorted(set(out))


def reuse_problems(old_beats: list[dict], new_beats: list[dict], redo: list[int]) -> list[str]:
    """Scenes that are reused must be exactly what was rendered: same kind, words, voice text, picture."""
    if len(old_beats) != len(new_beats):
        return [f"the old run has {len(old_beats)} scenes, the storyboard {len(new_beats)}: "
                "adding or removing scenes needs a full render"]
    out = []
    for i, (o, n) in enumerate(zip(old_beats, new_beats)):
        if i in redo:
            continue
        for key in ("kind", "text", "voice_text", "visual"):
            if (o.get(key) or "") != (n.get(key) or ""):
                out.append(f"scene {i + 1}: «{key}» differs from the run being reused; "
                           "redo it too (--redo) or fix the storyboard")
                break
    return out


# --- audio ------------------------------------------------------------------------------------

def decode(path: Path) -> np.ndarray:
    """Any audio file -> mono float32 at 44.1 kHz (the decoder the video itself is muxed with)."""
    proc = subprocess.run([ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-i", str(path),
                           "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {proc.stderr.decode('utf-8', 'replace')[-500:]}")
    return np.frombuffer(proc.stdout, dtype="<f4").copy()


def write_wav(path: Path, x: np.ndarray) -> None:
    pcm = (np.clip(x, -1.0, 1.0) * 32767.0).round().astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def _fade(x: np.ndarray, fin: int, fout: int) -> np.ndarray:
    x = x.copy()
    if fin:
        x[:fin] *= np.linspace(0.0, 1.0, fin, endpoint=False, dtype=np.float32)
    if fout:
        x[-fout:] *= np.linspace(1.0, 0.0, fout, endpoint=False, dtype=np.float32)
    return x


def splice_audio(old: np.ndarray, s_old: float, e_old: float, new: np.ndarray, ns: float, ne: float,
                 fps: int) -> tuple[np.ndarray, int]:
    """Replace the speech [s_old, e_old] of `old` by the speech [ns, ne] of `new`.

    The joins sit a hair outside the speech, in the pauses, with FADE-long fades; the pauses on both
    sides keep their original length. The length change is padded up to whole video frames (< 1 frame
    of extra pause after the line). Returns (audio, shift in frames)."""
    m = int(round(FADE * SR))
    a, b = int(round(s_old * SR)) - m, int(round(e_old * SR)) + m
    c, d = int(round(ns * SR)) - m, int(round(ne * SR)) + m
    pre = _fade(old[:a], 0, m)
    mid = new[max(c, 0):d]
    if c < 0:
        mid = np.concatenate([np.zeros(-c, np.float32), mid])
    mid = _fade(mid, m, m)
    post = _fade(old[b:], m, 0)
    spf = SR // fps if SR % fps == 0 else None
    if spf is None:
        raise ValueError("sample rate is not a multiple of fps")
    delta = len(pre) + len(mid) + len(post) - len(old)
    pad = (-delta) % spf
    # the pad is room tone: the start of the pause after the speech, so no digital silence appears
    tone = old[b:b + pad]
    tone = _fade(tone, min(m, pad), min(m, pad)) if len(tone) == pad and pad else np.zeros(pad, np.float32)
    out = np.concatenate([pre, mid, tone, post])
    return out, (len(out) - len(old)) // spf


# --- timeline ---------------------------------------------------------------------------------

def _shift_beat(b: dict, dt: float) -> dict:
    return {k: round(v + dt, 3) for k, v in b.items()}


def splice_timeline(old: dict, i: int, new_words: list[dict], ns: float, shift_frames: int, fps: int,
                    old_text_len: int, new_text_len: int, audio: str, new_spoken: list[dict] | None = None) -> dict:
    """Timeline of the run with scene `i` re-voiced. `new_words`: its caption words, times from the
    start of the new clip (speech starts at `ns`). Scene i starts where it did; the voice of scene i
    begins where the old one did; everything after moves by `shift_frames` whole frames."""
    dt = shift_frames / fps
    ob = old["beats"][i]
    words_old = old["words"]
    inside = [w for w in words_old if ob["start"] <= w["start"] < ob["end"]]
    if not inside:
        raise ValueError(f"scene {i + 1} has no words in the old timeline")
    s_old = inside[0]["start"]
    off = s_old - ns
    redone = [{**w, "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3)} for w in new_words]
    speech_end = redone[-1]["end"]
    dchar = new_text_len - old_text_len
    words, base = [], None
    for w in words_old:
        if w["start"] < ob["start"]:
            words.append(dict(w))
        elif w["start"] >= ob["end"]:
            words.append({**w, "start": round(w["start"] + dt, 3), "end": round(w["end"] + dt, 3),
                          "char": w["char"] + dchar})
        elif base is None:
            base = len(words)
            words.extend({**x, "char": x["char"] + inside[0]["char"]} for x in redone)
    beats = []
    for k, b in enumerate(old["beats"]):
        if k < i:
            beats.append(dict(b))
        elif k == i:
            beats.append({"start": b["start"], "end": round(b["end"] + dt, 3), "speech_end": speech_end})
        else:
            beats.append(_shift_beat(b, dt))
    out = copy.deepcopy({k: v for k, v in old.items() if k not in ("beats", "words", "spoken")})
    # real times of spoken words (lines with a voice_text): scene i gets the new take's, later scenes move along
    spoken = {k: [dict(w) if int(k) < i else {**w, "start": round(w["start"] + dt, 3), "end": round(w["end"] + dt, 3)} for w in ws]
              for k, ws in (old.get("spoken") or {}).items() if int(k) != i}
    if new_spoken:
        spoken[str(i)] = [{**w, "start": round(w["start"] + off, 3), "end": round(w["end"] + off, 3)} for w in new_spoken]
    if spoken:
        out["spoken"] = spoken
    out.update({"audio": audio, "duration": round(old["duration"] + dt, 3), "beats": beats, "words": words})
    return out
