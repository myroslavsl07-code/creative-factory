"""Russian narrator voice: ESpeech-TTS (F5-TTS fine-tune, Apache-2.0) cloned from a short sample.

Runs in its own environment (.venv-tts, Python 3.12 + PyTorch CUDA), not in the factory's venv:

    .venv-tts/Scripts/python factory/espeech_tts.py --ref projects/<slug>/assets/narrator_ref.wav \
        --text @voice.txt -o out.wav --speed 0.85

Blank lines in the text split it into blocks: each block is voiced in one pass (natural intonation
across sentences) in several takes, Whisper picks the take that matches the text best.

The sample's transcript is read from <ref>.txt next to it; if missing, Whisper large-v3-turbo writes
it once (check and fix it by hand: a wrong transcript makes the clone mumble). Stress marks come from
RUAccent. Models live in models/ (VC_MODELS_DIR): espeech/, vocos/, hf/ (Whisper, RUAccent cache). A copy on a
fast disk (`voice.fast_models_dir` in config.yaml or VC_FAST_MODELS_DIR) is read instead when it is there.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _models_dir() -> Path:
    """VC_MODELS_DIR from the environment or the repo's .env (as the factory reads it), else ./models."""
    if not os.environ.get("VC_MODELS_DIR") and (ROOT / ".env").exists():
        for line in (ROOT / ".env").read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("VC_MODELS_DIR=") and line.split("=", 1)[1].strip():
                return Path(line.split("=", 1)[1].strip().strip('"'))
    return Path(os.environ.get("VC_MODELS_DIR") or ROOT / "models")


def _fast_dir() -> Path | None:
    """VC_FAST_MODELS_DIR, else `voice.fast_models_dir` of config.yaml (read as a line: this environment has no factory code)."""
    import re
    d = os.environ.get("VC_FAST_MODELS_DIR")
    if d is None and (ROOT / "config.yaml").exists():
        m = re.search(r"^  fast_models_dir:[ \t]*[\"']?([^\"'#\r\n]*)", (ROOT / "config.yaml").read_text(encoding="utf-8-sig"), re.M)
        d = m.group(1).strip() if m else ""
    return Path(d) if d else None


MODELS, FAST = _models_dir(), _fast_dir()


def model_dir(name: str) -> Path:
    """The folder of one model: its copy on the fast disk when there is a finished one, else the one in VC_MODELS_DIR."""
    return FAST / name if FAST and (FAST / name).is_dir() and (FAST / f"{name}.ok").is_file() else MODELS / name


os.environ.setdefault("HF_HOME", str(model_dir("hf")))
# pydub and the Whisper pipeline call `ffmpeg`: models/bin/ffmpeg.exe (a copy of the factory's own)
os.environ["PATH"] = str(MODELS / "bin") + os.pathsep + os.environ.get("PATH", "")

SHORT_LETTERS, SHORT_SPEED = 16, 0.7       # a line of at most this many letters is voiced this much slower
MODEL_CFG = dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4)


_ASR = None


def asr(audio, sr: int | None = None, device: str | None = None) -> str:
    """Whisper large-v3-turbo, Russian. `audio` is a file path or a float array (then give sr).
    Runs on the GPU when there is a CUDA one, else on the CPU (slower, same result)."""
    global _ASR
    if _ASR is None:
        import torch
        from transformers import pipeline
        device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        _ASR = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device=device)
    if not isinstance(audio, (str, Path)):
        audio = {"raw": audio, "sampling_rate": sr}
    else:
        import soundfile as sf
        data, rate = sf.read(str(audio), dtype="float32")
        audio = {"raw": data.mean(1) if data.ndim > 1 else data, "sampling_rate": rate}
    return _ASR(audio, generate_kwargs={"language": "russian"})["text"].strip()


def transcript(ref: Path, device: str) -> str:
    txt = ref.with_suffix(".txt")
    if txt.exists():
        return txt.read_text(encoding="utf-8").strip()
    text = asr(ref, device=device).rstrip("»")
    txt.write_text(text + "\n", encoding="utf-8")
    print(f"transcript written to {txt}: {text}", file=sys.stderr)
    return text


def score(text: str, heard: str) -> float:
    """1.0 = Whisper heard exactly the text: strict word-level score (translit.word_score)."""
    try:
        from translit import word_score          # run as a script: factory/ is on sys.path
    except ImportError:
        from factory.translit import word_score
    return word_score(text, heard)


def accentizer():
    from ruaccent import RUAccent
    acc = RUAccent()
    acc.load(omograph_model_size="turbo3.1", use_dictionary=True, tiny_mode=False,
             workdir=str(model_dir("ruaccent")))
    return acc


def blocks(spec: str) -> list[str]:
    """Text or @file: blocks are separated by blank lines; each block is voiced in one pass
    (intonation flows across its sentences), and blocks are joined with a pause."""
    raw = Path(spec[1:]).read_text(encoding="utf-8") if spec.startswith("@") else spec
    return [" ".join(b.split()) for b in raw.split("\n\n") if b.strip()]


def block_speed(text: str, speed: float) -> tuple[str, float]:
    """A block may start with [×0.8]: its tempo relative to --speed (a slow, weighty hook line)."""
    import re
    m = re.match(r"\[×?([\d.]+)\]\s*", text)
    return (text[m.end():], speed * float(m.group(1))) if m else (text, speed)


def word_times(asr_out: dict, text: str, offset: float, dur: float) -> list[dict]:
    """Times of the script's words: Whisper word stamps when it heard the same number of words,
    otherwise the take's length spread over the words by their length."""
    words = text.split()
    chunks = [c for c in asr_out.get("chunks", []) if c.get("text", "").strip()]
    out = []
    if len(chunks) == len(words) and all(c["timestamp"][0] is not None for c in chunks):
        for w, c in zip(words, chunks):
            a, b = c["timestamp"]
            b = b if b is not None else dur
            out.append({"text": w, "start": round(offset + min(a, dur), 3), "end": round(offset + min(b, dur), 3)})
        return out
    total = sum(len(w) + 1 for w in words)
    t = 0.0
    for w in words:
        d = dur * (len(w) + 1) / total
        out.append({"text": w, "start": round(offset + t, 3), "end": round(offset + t + d * 0.9, 3)})
        t += d
    return out


def beat_pieces(b: dict, split_gap: float = 0.8, turn_gap: float = 0.25) -> list[dict]:
    """A beat as the pieces voiced one by one: [{text, speaker, level, lead}]. A new piece starts at
    `pause_before` (after a long pause) and around every phrase of `says` ([{speaker, text, level?}]: a
    phrase of the beat another character says, after a short turn-taking pause). The rest is the beat's
    own `speaker` (None = the narrator) at the beat's own `level` (None = normal, `whisper`, ...)."""
    import re
    text = b["text"]
    marks, ranges, pos = {0: 0.0}, [], 0
    pb = b.get("pause_before")
    if pb and pb in text and text.index(pb) > 0:
        marks[text.index(pb)] = split_gap
    for s in b.get("says") or []:
        k = text.find(s["text"], pos)
        if k < 0:
            continue
        end = pos = k + len(s["text"])
        marks.setdefault(k, turn_gap)
        if end < len(text):
            marks.setdefault(end, turn_gap)
        ranges.append((k, end, s.get("speaker"), s.get("level", b.get("level"))))
    cuts = sorted(marks) + [len(text)]
    pieces = []
    for a, z in zip(cuts, cuts[1:]):
        piece = text[a:z].strip()
        if not re.search(r"\w", piece):          # a lone dash between two speakers
            continue
        who, level = next(((sp, lv) for k, e, sp, lv in ranges if k <= a < e), (b.get("speaker"), b.get("level")))
        pieces.append({"text": piece, "speaker": who, "level": level, "lead": marks[a] if pieces else 0.0})
    return pieces


def plan_units(job: dict) -> list[dict]:
    """Units voiced in one TTS pass. By default one beat = one unit. Beats with the same `group`
    (neighbours, the same speaker) share a unit, so intonation flows across them; `pause_before`
    and `says` split a beat into several units (see beat_pieces). Cuts stay on each beat's own words."""
    units = []
    for i, b in enumerate(job["beats"]):
        gap = job.get("gap", 0.45) + b.get("pause_after", 0.0)
        for j, p in enumerate(beat_pieces(b, job.get("split_gap", 0.8), job.get("turn_gap", 0.25))):
            if (j == 0 and b.get("group") and units and units[-1]["group"] == b["group"]
                    and units[-1]["speaker"] == p["speaker"] and units[-1]["level"] == p["level"]):
                units[-1]["text"] += " " + p["text"]
                units[-1]["parts"].append((i, p["text"]))
                units[-1]["gap"] = gap
            else:
                units.append({"trim": bool(b.get("trim")), "text": p["text"], "speed": b.get("speed", 1.0),
                              "group": b.get("group") if j == 0 else None, "speaker": p["speaker"], "level": p["level"],
                              "parts": [(i, p["text"])], "lead": p["lead"], "gap": gap})
    return units


def pitched(wav, sr: int, semitones: float):
    """The same take a few semitones lower or higher, the same length: another character from one sample."""
    if not semitones:
        return wav
    import librosa
    return librosa.effects.pitch_shift(wav.astype("float32"), sr=sr, n_steps=float(semitones))


TAKE_CACHE = Path(os.environ.get("VC_VOICE_CACHE") or ROOT / ".cache" / "draft_voice")
TAKE_CACHE_VERSION = 1          # raise it when the way a take is made changes


def take_key(text: str, speed: float, seed: int, takes: int, nfe: int, ref: str) -> str:
    """What decides a free take: the line, its tempo, the seeds tried, the diffusion steps, the voice
    sample (its path, size and time) and the model file. Same key = the same chosen take."""
    import hashlib
    import json

    def stamp(path: Path) -> list:
        return [str(path), path.stat().st_size, int(path.stat().st_mtime)] if path.exists() else [str(path)]
    k = {"v": TAKE_CACHE_VERSION, "text": text, "speed": round(float(speed), 4), "seed": seed, "takes": takes,
         "nfe": nfe, "ref": stamp(Path(ref)), "ref_txt": stamp(Path(ref).with_suffix(".txt")),
         "model": stamp(MODELS / "espeech" / "espeech_tts_rlv2.pt")}
    return hashlib.sha256(json.dumps(k, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:24]


def take_load(key: str):
    """(score, wav, sr, stamped) of a take chosen before for this key, or None."""
    import json
    import numpy as np
    d = TAKE_CACHE / key
    try:
        meta = json.loads((d / "take.json").read_text(encoding="utf-8"))
        return meta["score"], np.load(d / "take.npy"), meta["sr"], meta["stamped"]
    except (OSError, ValueError, KeyError):
        return None


def take_save(key: str, sc: float, wav, sr: int, stamped: dict) -> None:
    """Keep the chosen take: the next render of the same line costs no synthesis and no Whisper."""
    import json
    import numpy as np
    d = TAKE_CACHE / key
    d.mkdir(parents=True, exist_ok=True)
    np.save(d / "take.npy", np.asarray(wav, dtype="float32"))
    chunks = [{"text": c.get("text", ""), "timestamp": list(c["timestamp"])} for c in stamped.get("chunks", [])]
    (d / "take.json").write_text(json.dumps({"score": float(sc), "sr": int(sr),
                                             "stamped": {"text": stamped.get("text", ""), "chunks": chunks}},
                                            ensure_ascii=False), encoding="utf-8")


_KEPT: dict = {}


def best_takes(lines: list[dict], job: dict, use_cache: bool, clock: dict) -> tuple[dict, int]:
    """{key: (score, wav, stamped)} for every line. Takes are tried in the order of their seeds until Whisper hears a
    line word for word. Whisper checks a take in its own thread while the next line is already being voiced:
    the same takes win as one by one, in less time."""
    import time
    from collections import deque
    from concurrent.futures import ThreadPoolExecutor
    import numpy as np
    done, sr, nfe = {}, 24000, job.get("nfe", 32)
    queue: deque = deque()
    for ln in lines:
        if ln["key"] in done or any(q["key"] == ln["key"] for q, _ in queue):
            clock["cached"] += 1
            continue
        kept = take_load(ln["key"]) if use_cache else None
        if kept:
            done[ln["key"]], sr = (kept[0], kept[1], kept[3]), kept[2]
            clock["cached"] += 1
        else:
            queue.append((ln, 0))
    if not queue:
        return done, sr
    if "card" not in _KEPT:                          # the graphics card is for one at a time (gpu_queue.py); it is given back when this process ends
        import gpu_queue
        _KEPT["card"] = gpu_queue.card()
        _KEPT["card"].__enter__()
    t0 = time.monotonic()                            # the models load at the first line that is not in the cache
    tts = _KEPT.get(nfe) or Synth(Path(job["ref"]), nfe)
    _KEPT[nfe] = tts                                 # the next job of this process does not load it again
    asr(np.zeros(8000, dtype="float32"), 16000)      # load Whisper now, so it is counted as loading (the two
                                                     # models cannot be imported from two threads at once: tried 16.12.2026)
    clock["load"] = time.monotonic() - t0

    def check(wav, rate: int):
        t = time.monotonic()                         # one Whisper pass gives what was heard (to pick the take) and the word times
        out = _ASR({"raw": wav, "sampling_rate": rate}, return_timestamps="word", generate_kwargs={"language": "russian"})
        clock["asr"] += time.monotonic() - t
        return out

    best: dict = {}
    waiting: deque = deque()                         # takes that Whisper is listening to
    with ThreadPoolExecutor(1) as ear:
        while queue or waiting:
            while waiting and (waiting[0][3].done() or not queue):
                ln, k, wav, heard = waiting.popleft()
                stamped = heard.result()
                sc = score(ln["text"], stamped["text"].strip())
                print(f"  take {k + 1}: {sc:.2f} heard: {stamped['text'].strip()}", flush=True)
                if ln["key"] not in best or sc > best[ln["key"]][0]:
                    best[ln["key"]] = (sc, wav, stamped)
                if sc >= 0.999 or k + 1 >= job.get("takes", 3):      # word for word: no need for more
                    done[ln["key"]] = b = best.pop(ln["key"])
                    if use_cache:
                        take_save(ln["key"], b[0], b[1], sr, b[2])
                else:
                    queue.appendleft((ln, k + 1))
            if queue:
                ln, k = queue.popleft()
                t = time.monotonic()
                wav, sr = tts(ln["text"], ln["speed"], job.get("seed", 7) + k, ln["ref"])
                clock["tts"] += time.monotonic() - t
                clock["takes"] += 1
                waiting.append((ln, k, wav, ear.submit(check, wav, sr)))
    return done, sr


def run_job(job_path: Path) -> None:
    """Factory entry: voice every beat of a video, pick the clearest take, time its words.
    job.json: {ref, speed, gap, takes, nfe (diffusion steps, 32), seed, beats: [{text, speed?, speaker?, says?}], out_wav, out_json,
    speakers?: {name: {ref?, speed?, pitch?}}}: a character's own sample, tempo and pitch (semitones)."""
    import copy
    import json
    import numpy as np
    import soundfile as sf
    try:
        from loudness import TARGET_DB, cleaned, leveled, offset_of      # run as a script: factory/ is on sys.path
    except ImportError:
        from factory.loudness import TARGET_DB, cleaned, leveled, offset_of
    job = json.loads(job_path.read_text(encoding="utf-8"))
    spans = []
    clock = {"load": 0.0, "tts": 0.0, "asr": 0.0, "takes": 0}      # where the seconds go
    clock["cached"] = 0
    use_cache = job.get("cache", True)
    parts, beats, words, t, sr = [], [None] * len(job["beats"]), [], 0.0, 24000
    units = plan_units(job)
    lines = []                                       # what to say for every unit, in which voice and at which tempo
    for u in units:
        who = (job.get("speakers") or {}).get(u["speaker"]) or {}
        speed = job.get("speed", 1.0) * u["speed"] * who.get("speed", 1.0)
        if sum(ch.isalpha() for ch in u["text"]) <= SHORT_LETTERS:   # the model rushes and swallows a very short line
            speed *= SHORT_SPEED
        ref = who.get("ref") or job["ref"]
        lines.append({"text": u["text"], "speed": speed, "ref": ref,
                      "key": take_key(u["text"], speed, job.get("seed", 7), job.get("takes", 3), job.get("nfe", 32), ref)})
    takes, sr = best_takes(lines, job, use_cache, clock)
    for u_i, u in enumerate(units):
        who = (job.get("speakers") or {}).get(u["speaker"]) or {}
        best = takes[lines[u_i]["key"]]
        wav, stamped = best[1].astype("float32"), copy.deepcopy(best[2])      # a line said twice shares its take
        if u["trim"]:                          # cut the silence the model puts before the first word (keep 0.1 s)
            loud = np.flatnonzero(np.abs(wav) > 0.01)
            cut = max(0, int(loud[0]) - int(0.1 * sr)) if len(loud) else 0
            if cut:
                wav = wav[cut:]
                for c in stamped.get("chunks", []):          # the word times move with the cut
                    c["timestamp"] = tuple(None if x is None else max(0.0, x - cut / sr) for x in c["timestamp"])
        dur = len(wav) / sr
        # the character's pitch goes on AFTER the take is chosen and timed: Whisper mishears a short
        # pitch-shifted line that a person hears fine; the length does not change
        wav = pitched(wav, sr, who.get("pitch", 0)).astype("float32")
        # every line at the same level, whoever says it; a whisper is quieter by its own offset
        wav = leveled(cleaned(wav, sr), sr, job.get("level_db") or TARGET_DB, offset_of(u["level"]))
        if u["lead"]:
            parts.append(np.zeros(int(sr * u["lead"]), dtype="float32"))
            t += u["lead"]
        uw = word_times(stamped, u["text"], t, dur)
        pos = 0
        for i, piece in u["parts"]:            # the words of every beat in this unit
            n = len(piece.split())
            ws = uw[pos:pos + n]
            pos += n
            words += ws
            if beats[i] is None:
                beats[i] = {"start": ws[0]["start"], "end": ws[-1]["end"], "match": round(best[0], 3)}
            else:                              # a beat of several pieces is as clear as its worst piece
                beats[i].update(end=ws[-1]["end"], match=min(beats[i]["match"], round(best[0], 3)))
        if len(u["parts"]) == 1 and u["parts"][0][1] == job["beats"][u["parts"][0][0]]["text"]:
            beats[u["parts"][0][0]].update(start=round(t, 3), end=round(t + dur, 3))   # whole-beat unit: as before
        parts.append(wav)
        spans.append({"start": round(t, 3), "end": round(t + dur, 3), "speaker": u["speaker"], "level": u["level"],
                      "text": u["text"], "heard": str(stamped.get("text") or "").strip()})   # QA: captions = voice
        t += dur
        if u_i < len(units) - 1:
            parts.append(np.zeros(int(sr * u["gap"]), dtype="float32"))
            t += u["gap"]
        print(f"unit {u_i + 1}{' [' + u['speaker'] + ']' if u['speaker'] else ''}: {dur:.2f}s match {best[0]:.2f}", flush=True)
    sf.write(job["out_wav"], np.concatenate(parts), sr)
    clock = {k: round(v, 1) if isinstance(v, float) else v for k, v in clock.items()}
    print(f"time: load {clock['load']} s, synthesis {clock['tts']} s, Whisper {clock['asr']} s; "
          f"{clock['takes']} takes for {len(units)} lines, {clock['cached']} lines from the cache", flush=True)
    Path(job["out_json"]).write_text(json.dumps({"duration": round(t, 3), "beats": beats, "words": words, "spans": spans,
                                                 "clock": clock},
                                                ensure_ascii=False, indent=1), encoding="utf-8")


class Synth:
    """The cloned voice, loaded once."""

    def __init__(self, ref: Path, nfe: int = 32):
        import soundfile as sf
        import torch
        import torchaudio

        def _load(path, *args, **kwargs):   # torchaudio ≥2.9 loads via torchcodec, which needs ffmpeg DLLs
            data, sr = sf.read(str(path), dtype="float32", always_2d=True)
            return torch.from_numpy(data.T.copy()), sr
        torchaudio.load = _load
        from f5_tts.infer.utils_infer import infer_process, load_model, load_vocoder, preprocess_ref_audio_text
        from f5_tts.model import DiT
        self.torch, self.infer, self.nfe = torch, infer_process, nfe
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.acc = accentizer()
        self.model = load_model(DiT, MODEL_CFG, str(model_dir("espeech") / "espeech_tts_rlv2.pt"),
                                vocab_file=str(model_dir("espeech") / "vocab.txt"), device=self.device)
        self.vocoder = load_vocoder(vocoder_name="vocos", is_local=True, local_path=str(model_dir("vocos")),
                                    device=self.device)
        self._prep, self._refs, self.ref = preprocess_ref_audio_text, {}, str(ref)
        self.sample(self.ref)

    def sample(self, ref: str):
        """A voice sample ready for the model (kept: a video switches between its characters)."""
        if ref not in self._refs:
            self._refs[ref] = self._prep(ref, self.acc.process_all(transcript(Path(ref), self.device)))
        return self._refs[ref]

    def __call__(self, text: str, speed: float, seed: int, ref: str | None = None):
        self.torch.manual_seed(seed)
        ref_audio, ref_text = self.sample(ref or self.ref)
        wav, sr, _ = self.infer(ref_audio, ref_text, self.acc.process_all(text), self.model, self.vocoder,
                                nfe_step=self.nfe, speed=speed, device=self.device)
        return wav, sr


def main() -> None:
    if len(sys.argv) == 3 and sys.argv[1] == "--job":
        return run_job(Path(sys.argv[2]))
    if len(sys.argv) > 2 and sys.argv[1] == "--jobs":      # a batch: the models load once for all the episodes
        for p in sys.argv[2:]:
            run_job(Path(p))
            print(f"JOB DONE {p}", flush=True)
        return None
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", required=True, type=Path)
    ap.add_argument("--text", required=True, help="text or @file.txt; blank line = new block (pause)")
    ap.add_argument("-o", "--out", required=True, type=Path, help="wav: all blocks joined; takes go next to it")
    ap.add_argument("--speed", type=float, default=1.0)
    ap.add_argument("--nfe", type=int, default=64, help="diffusion steps: more = cleaner, slower")
    ap.add_argument("--takes", type=int, default=3, help="takes per block; Whisper picks the clearest")
    ap.add_argument("--pause", type=float, default=0.9, help="seconds between blocks")
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()

    import numpy as np
    import soundfile as sf
    import torch
    import torchaudio

    def _load(path, *args, **kwargs):   # torchaudio ≥2.9 loads via torchcodec, which needs ffmpeg DLLs
        data, sr = sf.read(str(path), dtype="float32", always_2d=True)
        return torch.from_numpy(data.T.copy()), sr
    torchaudio.load = _load
    from f5_tts.infer.utils_infer import infer_process, load_model, load_vocoder, preprocess_ref_audio_text
    from f5_tts.model import DiT

    device = "cuda" if torch.cuda.is_available() else "cpu"
    ref_text = transcript(a.ref, device)
    acc = accentizer()
    model = load_model(DiT, MODEL_CFG, str(model_dir("espeech") / "espeech_tts_rlv2.pt"),
                       vocab_file=str(model_dir("espeech") / "vocab.txt"), device=device)
    vocoder = load_vocoder(vocoder_name="vocos", is_local=True, local_path=str(model_dir("vocos")), device=device)
    ref_audio, ref_text = preprocess_ref_audio_text(str(a.ref), acc.process_all(ref_text))

    takes_dir = a.out.with_suffix("")
    takes_dir.mkdir(parents=True, exist_ok=True)
    parts, sr = [], 24000
    for bi, text in enumerate(blocks(a.text), 1):
        text, speed = block_speed(text, a.speed)
        best = None
        for k in range(a.takes):
            torch.manual_seed(a.seed + k)
            wav, sr, _ = infer_process(ref_audio, ref_text, acc.process_all(text), model, vocoder,
                                       nfe_step=a.nfe, speed=speed, device=device)
            sc = score(text, asr(wav, sr, device))
            sf.write(str(takes_dir / f"b{bi:02d}_take{k + 1}.wav"), wav, sr)
            print(f"block {bi} take {k + 1}: {len(wav) / sr:.2f}s  match {sc:.2f}", flush=True)
            if best is None or sc > best[0]:
                best = (sc, wav)
        print(f"block {bi}: take with match {best[0]:.2f}", flush=True)
        if parts:
            parts.append(np.zeros(int(sr * a.pause), dtype="float32"))
        parts.append(best[1].astype("float32"))
    sf.write(str(a.out), np.concatenate(parts), sr)
    print(f"{a.out}  {sum(len(p) for p in parts) / sr:.2f}s")


if __name__ == "__main__":
    main()
