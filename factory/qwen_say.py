"""Voices that act: Qwen3-TTS (Alibaba, Apache-2.0) on the local graphics card, $0.

Runs in the engine's own environment (`voice.draft.home`, F:/qwen-tts: venv, VoiceDesign, Base), not in the
factory's. A hero is a short sample invented from a description (`assets/voices/<name>.wav` + `.yaml`); the
VoiceDesign model continues that sample and follows a direction in plain English («terrified, voice cracks»),
so every line is the same person in another mood:

    F:/qwen-tts/venv/Scripts/python factory/qwen_say.py --job job.json [--jobs a.json b.json ...]
    F:/qwen-tts/venv/Scripts/python factory/qwen_say.py --serve        # the one that works for everybody, see gpu_queue.py

A line is said several times. Whisper hears every take (are all the words there, when is each one said), the
voice print tells whether it is still the same person, the melody whether it is alive; the best take whose stresses
are right (voice_stress.py: the two best first, the next ones only when both are wrong) wins and is kept in
`.cache/draft_voice/qwen`. A line without a good take is said again, up to `rounds` times.
"""
from __future__ import annotations

import contextlib
import copy
import gc
import hashlib
import io
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "factory"))
from espeech_tts import plan_units                                            # noqa: E402  (HF_HOME, ffmpeg on PATH)

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
import numpy as np                                                             # noqa: E402

import gpu_queue                                                               # noqa: E402
import voice_ear as ear                                                        # noqa: E402
import voice_stress as vs                                                      # noqa: E402
from loudness import TARGET_DB, cleaned, leveled, offset_of                    # noqa: E402

VERSION = 1                       # raise it when the way a take is made or chosen changes
CACHE = Path(os.environ.get("VC_VOICE_CACHE") or ROOT / ".cache" / "draft_voice") / "qwen"
REFS = CACHE.parent / "stress"
SR = 24000
GOOD = {"text": 0.985, "like": 0.30}      # a take is good enough: every word heard, his own voice
FRAMES, SAMPLE = 1650, 140        # 12.5 frames are a second: what one handful may hold, how much of it a hero's sample takes
EARS = 4                          # takes Whisper hears at once
WRONG = 0.0                       # a word is said with the wrong stress when a wrong sample is nearer than the right one (tried on 534 words with known
                                  # stresses, one sample voice against the other: 6 of 352 right words are refused, 24 of 182 wrong ones get through)
STRESS_VOICES = [ROOT / "library" / "voices_local" / "ru" / f"{n}.wav" for n in ("m142_lv9682", "m137_2826")]
STRESS_PY = ROOT / ".venv-tts" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
PLAIN = "Natural, lively, expressive, with clear rises and falls of the melody."


def say_key(u: dict, v: dict, job: dict) -> str:
    wav = Path(v["wav"])
    k = [VERSION, u["text"], u.get("direct") or "", v["text"], v.get("describe") or "", wav.stat().st_size, int(wav.stat().st_mtime),
         job.get("seed", 1), job.get("takes", 4), job.get("rounds", 3), u.get("stress") or ""]
    return hashlib.sha256(json.dumps(k, ensure_ascii=False).encode("utf-8")).hexdigest()[:24]


def frames_for(text: str) -> int:
    """the longest a line may be: about twice its usual length"""
    return int(12.5 * (len(text) / 7 + 4))


def handfuls(go, xs: list, n: int, full: type[BaseException], clear=lambda: None) -> list:
    """go(part) for `n` of xs at a time -> all the answers. A handful that does not fit on the card is halved, down to one."""
    out, i = [], 0
    while i < len(xs):
        part = xs[i:i + n]
        try:
            got = go(part)
        except full:
            if len(part) == 1:
                raise
            got = None
        if got is None:              # not inside `except`: the error holds on to everything the failed try had put on the card
            clear()
            got = handfuls(go, part, (len(part) + 1) // 2, full, clear)
        out += got
        i += n
    return out


class Card:
    """What is on the graphics card: the voice model or Whisper, never both (8 GB). The other one waits in the computer's memory: from
    there it is back in a second or two, from the disk it takes ten times longer."""

    def __init__(self, home: Path):
        import torch
        self.home, self.torch, self.k, self.codes, self.on, self.maker = home, torch, {}, {}, None, None
        torch.cuda.set_per_process_memory_fraction(0.70)     # a full card swaps into RAM and is ten times slower

    def _clear(self) -> None:
        gc.collect()
        self.torch.cuda.empty_cache()

    def _move(self, name: str, where: str) -> None:
        if name == "voice":
            w = self.k["voice"]
            w.model.to(where)
            w.model.speech_tokenizer.model.to(where)
            w.model.speech_tokenizer.device = w.device = self.torch.device(where)
        else:
            p = self.k["ear"]
            p.model.to(where)
            p.device = self.torch.device(where)

    def _only(self, name: str | None) -> None:
        """`name` is on the card, the other model beside it."""
        if self.on != name:
            if self.on in self.k:
                self._move(self.on, "cpu")
                gc.collect()
                self.torch.cuda.empty_cache()
            if name in self.k:
                self._move(name, "cuda:0")
            self.on = name

    def park(self) -> None:
        """Everything off the card, ready to come back."""
        self._only(None)
        self.k.pop("prints", None)
        gc.collect()
        self.torch.cuda.empty_cache()

    def voice(self):
        self._only("voice")
        if "voice" not in self.k:
            from qwen_tts import Qwen3TTSModel
            w = Qwen3TTSModel.from_pretrained(str(self.home / "VoiceDesign"), device_map="cuda:0", dtype=self.torch.bfloat16,
                                              attn_implementation="sdpa")
            # this model was made to invent voices; given the codes of a sample it continues that voice, and still
            # obeys the direction. It has no slot for a voice print, so none is passed.
            w.model.generate_speaker_prompt = lambda p: [None] * len(p["ref_code"])
            self.k["voice"] = w
        return self.k["voice"]

    def ear(self):
        self._only("ear")
        if "ear" not in self.k:
            from transformers import pipeline
            self.k["ear"] = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device="cuda:0",
                                     dtype=self.torch.float16)
            # word times need the attention of the decoder only, but the library then makes the encoder keep its own too, in the slow way: 2.9 GB for
            # every take. The encoder gets settings of its own: many takes at once find room, and it is faster
            enc = self.k["ear"].model.model.encoder
            own, whole = copy.deepcopy(enc.config), enc.forward
            own._attn_implementation = "sdpa"
            for m in enc.modules():
                if hasattr(m, "config"):
                    m.config = own
            enc.forward = lambda *a, output_attentions=None, **k: whole(*a, output_attentions=False, **k)
        return self.k["ear"]

    def prints(self):
        """The voice-print part of the Base model alone (a few MB)."""
        if "prints" not in self.k:
            from qwen_tts.core.models.configuration_qwen3_tts import Qwen3TTSConfig
            from qwen_tts.core.models.modeling_qwen3_tts import Qwen3TTSSpeakerEncoder, mel_spectrogram
            from safetensors import safe_open
            m, w = Qwen3TTSSpeakerEncoder(Qwen3TTSConfig.from_pretrained(str(self.home / "Base")).speaker_encoder_config), {}
            for f in (self.home / "Base").glob("*.safetensors"):
                with safe_open(str(f), "pt") as z:
                    w.update({k[16:]: z.get_tensor(k).float() for k in z.keys() if k.startswith("speaker_encoder.")})
            m.load_state_dict(w)
            m.eval().to("cuda:0")

            def go(x):
                with self.torch.inference_mode():
                    mel = mel_spectrogram(self.torch.from_numpy(x).unsqueeze(0), n_fft=1024, num_mels=128, sampling_rate=SR, hop_size=256,
                                          win_size=1024, fmin=0, fmax=12000).transpose(1, 2)
                    return m(mel.to("cuda:0"))[0].float().cpu().numpy()
            self.k["prints"] = go
        return self.k["prints"]

    def say(self, batch: list[dict], seed: int) -> list[np.ndarray]:
        """[{text, instruct, voice: {wav, text}}] -> the takes, 24 kHz."""
        w, torch = self.voice(), self.torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        for q in batch:
            if q["voice"]["wav"] not in self.codes:
                x, sr = w._load_audio_to_np(q["voice"]["wav"])
                self.codes[q["voice"]["wav"]] = w.model.speech_tokenizer.encode([x], sr=sr).audio_codes[0]
        tok = lambda s: w._tokenize_texts([s])[0]                              # noqa: E731
        ref = [self.codes[q["voice"]["wav"]] for q in batch]
        n = len(batch)
        kw = w._merge_generate_kwargs()
        kw["max_new_tokens"] = max(frames_for(q["text"]) for q in batch)
        with torch.inference_mode():
            codes, _ = w.model.generate(
                input_ids=[tok(w._build_assistant_text(q["text"])) for q in batch],
                instruct_ids=[tok(w._build_instruct_text(q["instruct"])) for q in batch],
                ref_ids=[tok(w._build_ref_text(q["voice"]["text"])) for q in batch],
                voice_clone_prompt=dict(ref_code=ref, ref_spk_embedding=[None] * n, x_vector_only_mode=[False] * n, icl_mode=[True] * n),
                languages=["Russian"] * n, non_streaming_mode=True, **kw)
            tail = [r[-25:].to(c.device) for r, c in zip(ref, codes)]          # two seconds of the sample let the decoder in
            wavs = [w.model.speech_tokenizer.decode([{"audio_codes": torch.cat([t, c])}])[0][0] for t, c in zip(tail, codes)]   # one by one: it fills the card
        torch.cuda.empty_cache()
        return [np.asarray(x[int(len(t) / max(1, len(t) + len(c)) * len(x)):], dtype="float32") for x, t, c in zip(wavs, tail, codes)]

    def hear(self, xs: list[np.ndarray]) -> list[dict]:
        """What Whisper hears in every take, `EARS` at once."""
        import librosa
        raw = [{"raw": librosa.resample(x, orig_sr=SR, target_sr=16000), "sampling_rate": 16000} for x in xs]
        go = lambda part: self.ear()([dict(x) for x in part], return_timestamps="word", generate_kwargs={"language": "russian"}, batch_size=EARS)   # noqa: E731
        out = handfuls(go, raw, EARS, self.torch.cuda.OutOfMemoryError, self._clear)   # a messy take makes Whisper write without end; it empties the dicts it gets
        return [{"text": r["text"].strip(), "chunks": [[c["text"].strip(), *c["timestamp"]] for c in r.get("chunks") or []]} for r in out]

    def feats(self, xs: list[np.ndarray]) -> list[np.ndarray]:
        """What the encoder of Whisper makes of every sound: 50 frames a second, each of length 1."""
        import librosa
        p, torch, out = self.ear(), self.torch, []
        for i in range(0, len(xs), EARS):
            y = [librosa.resample(x, orig_sr=SR, target_sr=16000) for x in xs[i:i + EARS]]
            f = p.feature_extractor(y, sampling_rate=16000, return_tensors="pt").input_features.to("cuda:0", torch.float16)
            with torch.inference_mode():
                h = p.model.model.encoder(f).last_hidden_state
                out += [torch.nn.functional.normalize(h[j, :max(4, int(len(q) / 16000 * vs.HZ))].float(), dim=1).cpu().numpy() for j, q in enumerate(y)]
        return out

    def samples(self, lines: list[dict]) -> str | None:
        """Has the obedient voice say the lines with the right and the wrong stresses (stress_refs.py); returns what went wrong."""
        import subprocess
        self._only(None)
        if self.maker is None or self.maker.poll() is not None:
            env = {k: v for k, v in os.environ.items() if k not in ("HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE")}
            self.maker = subprocess.Popen([str(STRESS_PY), str(ROOT / "factory" / "stress_refs.py")], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                          stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace", cwd=ROOT,
                                          env={**env, "PYTHONIOENCODING": "utf-8"})
        self.maker.stdin.write(json.dumps({"dir": str(REFS), "voices": [str(v) for v in STRESS_VOICES], "lines": lines}, ensure_ascii=False) + "\n")
        self.maker.stdin.flush()
        for row in self.maker.stdout:
            if row.startswith("REFS "):
                return json.loads(row[5:]).get("error")
        return "the stress voice (.venv-tts) stopped"

    def close(self) -> None:
        if self.maker:
            self.maker.stdin.close()
            self.maker.wait(30)
            self.maker = None


def load(key: str) -> dict | None:
    try:
        d = json.loads((CACHE / key / "take.json").read_text(encoding="utf-8"))
        return {**d, "wav": np.load(CACHE / key / "take.npy")}
    except (OSError, ValueError):
        return None


def save(key: str, t: dict) -> None:
    (CACHE / key).mkdir(parents=True, exist_ok=True)
    np.save(CACHE / key / "take.npy", t["wav"])
    (CACHE / key / "take.json").write_text(json.dumps({k: v for k, v in t.items() if k != "wav"}, ensure_ascii=False), encoding="utf-8")


_CARD: Card | None = None


def the_card(home: Path) -> Card:
    """One for the whole life of the program: the next episode finds the models where the last one left them."""
    global _CARD
    if _CARD is None or _CARD.home != home:
        if _CARD:
            _CARD.park()
            _CARD.k.clear()
            _CARD.close()
        _CARD = Card(home)
    return _CARD


def ref_key(u: dict) -> str:
    return hashlib.sha256(json.dumps([1, u["text"], u.get("stress") or "", [v.name for v in STRESS_VOICES]], ensure_ascii=False).encode("utf-8")).hexdigest()[:24]


class Stress:
    """Right stresses, checked over samples: {word: margin} of a take, or None when the line has nothing to check."""

    def __init__(self, card: Card, units: list[dict]):
        self.card, self.refs, self.why = card, {}, None
        if not (STRESS_PY.exists() and all(v.exists() for v in STRESS_VOICES)):
            self.why = "no .venv-tts or no sample voices"
            return
        new = {ref_key(u): {"key": ref_key(u), "text": u["text"], **({"marked": u["stress"]} if u.get("stress") else {})} for u in units
               if not (REFS / ref_key(u) / "ref.json").exists()}
        if new:
            self.why = card.samples(list(new.values()))

    def _ref(self, u: dict) -> dict | None:
        k = ref_key(u)
        if k not in self.refs:
            import soundfile as sf
            try:
                r = json.loads((REFS / k / "ref.json").read_text(encoding="utf-8"))
                self.refs[k] = {**r, "samples": [{**q, "x": sf.read(str(REFS / k / q["file"]), dtype="float32")[0]} for q in r["samples"]]}
            except (OSError, ValueError):
                self.refs[k] = None
        return self.refs[k]

    def look(self, pairs: list[tuple[dict, dict]]) -> None:
        """[(line, take)]: every take gets `stress`, {word number: margin}; an empty one = nothing to say against it."""
        have = [(u, t, self._ref(u)) for u, t in pairs]
        fresh = {id(q): q for _, _, r in have if r for q in r["samples"] if "feats" not in q}
        xs = [q["x"] for q in fresh.values()] + [t["wav"] for _, t, r in have if r and r["samples"]]
        F = iter(self.card.feats(xs)) if xs else iter(())
        for q in fresh.values():
            q["feats"] = next(F)
        for _, t, r in have:
            t["stress"] = {str(i): m for i, m in vs.margins(r["marked"], t["words"], next(F), r["samples"]).items()} if r and r["samples"] else {}


def right(t: dict) -> bool:
    return min(t.get("stress", {}).values(), default=0.0) >= WRONG


def choose(todo: dict, pool: dict, last: bool, look) -> dict:
    """{key: take} of the lines that are ready. Takes go from the best one down, two of every line at a time: `look` checks their stresses
    (None = no check). In the last round a line gets the take with the least wrong stress, when no one is right."""
    ready, wait, at = {}, [], 0
    good = lambda t: t["text"] >= GOOD["text"] and t["like"] >= GOOD["like"]                       # noqa: E731
    for key in todo:
        q = pool[key] = sorted(pool.get(key, []), key=lambda t: -t["value"])
        if q and (last or good(q[0])):
            if look is None:
                ready[key] = q[0]
            else:
                wait.append(key)
    while wait:
        part = {key: [t for t in pool[key] if good(t) or t is pool[key][0]][at:at + 2] for key in wait}
        look([(todo[key], t) for key, q in part.items() for t in q if "stress" not in t])
        for key, q in part.items():
            t = next((t for t in q if right(t)), None)
            if t:
                ready[key] = t
            elif not q and last:
                ready[key] = max((t for t in pool[key] if "stress" in t), key=lambda t: min(t["stress"].values(), default=0.0))
        wait, at = [key for key, q in part.items() if q and key not in ready], at + 2
    return ready


def voiced(units: list[dict], job: dict, use_cache: bool = True) -> dict:
    """{key: the chosen take} for every line. Each round says all the lines that have no good take yet."""
    done, todo, clock = {}, {}, {"say": 0.0, "listen": 0.0, "stress": 0.0, "takes": 0, "cached": 0}
    for u in units:
        t = load(u["key"]) if use_cache else None
        if u["key"] in done or u["key"] in todo:
            clock["cached"] += 1
        elif t:
            done[u["key"]] = t
            clock["cached"] += 1
        else:
            todo[u["key"]] = u
    if not todo:
        return done | {"clock": clock}
    card, pool, n, check = the_card(Path(job["home"])), {}, job.get("takes", 4), None
    if job.get("stress_check", True):
        t0 = time.monotonic()
        check = Stress(card, list(todo.values()))
        clock["stress"] += time.monotonic() - t0
        if check.why:
            print(f"stresses are NOT checked: {check.why}", flush=True)
            check = None

    def look(pairs):
        t0 = time.monotonic()
        check.look(pairs)
        clock["stress"] += time.monotonic() - t0
    for v in {id(u["voice"]): u["voice"] for u in todo.values()}.values():
        v["print"] = ear.print_of(card.prints(), v)
    for r in range(job.get("rounds", 3)):
        if not todo:
            break
        t0, items = time.monotonic(), []
        for u in todo.values():
            d = u.get("direct") or PLAIN
            for k in range(n):                       # half of the takes also hear who he is: closer to the voice, the other half act freer
                items.append({"u": u, "text": u["text"], "voice": u["voice"], "instruct": f"{u['voice'].get('describe', '')} {d}".strip() if k % 2 else d})
        items.sort(key=lambda q: len(q["text"]))
        takes, i = [], 0
        while i < len(items):                        # long lines go in smaller handfuls: at about FRAMES of sound the card is full
            b = min(job.get("batch", 8), max(1, int(FRAMES / (SAMPLE + frames_for(items[min(i + 7, len(items) - 1)]["text"])))))
            part = items[i:i + b]
            i += len(part)
            seed = job.get("seed", 1) * 1000 + r * 100 + i
            wavs = handfuls(lambda q, seed=seed: card.say(q, seed), part, len(part), card.torch.cuda.OutOfMemoryError, card._clear)
            takes += [(q["u"], x) for q, x in zip(part, wavs) if len(x) > SR // 4]
        clock["say"] += time.monotonic() - t0
        clock["takes"] += len(items)
        t0 = time.monotonic()
        for (u, x), h in zip(takes, card.hear([x for _, x in takes]) if takes else []):
            pool.setdefault(u["key"], []).append(ear.judge(x, SR, u["text"], u["voice"], lambda _, h=h: h, card.prints()))
        clock["listen"] += time.monotonic() - t0
        for key, t in choose(todo, pool, r == job.get("rounds", 3) - 1, look if check else None).items():
            if not right(t):
                W, bad = todo[key]["text"].split(), [int(i) for i, m in t["stress"].items() if m < WRONG]
                print(f"LISTEN: maybe a wrong stress in «{todo[key]['text']}»: " + ", ".join(W[i] for i in bad if i < len(W)), flush=True)
            t["tries"] = len(pool[key])
            done[key] = t
            if use_cache:
                save(key, t)
            del todo[key]
        print(f"round {r + 1}: {len(items)} takes, {len(todo)} lines left", flush=True)
    if todo:
        raise SystemExit("no sound at all for " + ", ".join(f"«{u['text']}»" for u in list(todo.values())[:3]) + ": the sample "
                         + ", ".join(sorted({Path(u["voice"]["wav"]).name for u in todo.values()})) + " makes the model stop at once. "
                         "Cut its last sentence (a question at the end does this) in the .wav and in the .yaml")
    return done | {"clock": clock}


def units_of(job: dict) -> list[dict]:
    units = plan_units(job)
    for u in units:
        name = u["speaker"] or job.get("narrator", "narrator")
        if name not in job["voices"]:
            raise SystemExit(f"no voice «{name}»: assets/voices/{name}.wav and .yaml")
        u["voice"] = job["voices"][name]
        beat = job["beats"][u["parts"][0][0]]
        u["direct"], u["stress"] = beat.get("direct"), beat.get("stress")
        u["key"] = say_key(u, u["voice"], job)
    return units


def behind(x: np.ndarray, cut: float, room: tuple = ((0.055, 0.35), (0.11, 0.18), (0.19, 0.08))) -> np.ndarray:
    """A voice from behind a door: nothing above `cut` Hz gets through, and a short echo of the room (`lowpass` of a speaker). Same length."""
    f = np.fft.rfftfreq(len(x), 1 / SR)
    y = np.fft.irfft(np.fft.rfft(x) / np.sqrt(1 + (f / cut) ** 6), len(x))
    out = y.copy()
    for sec, k in room:
        n = int(SR * sec)
        if n < len(x):
            out[n:] += k * y[:-n]
    return out.astype("float32")


def assemble(job: dict, units: list[dict], takes: dict) -> None:
    """The lines one after another: pauses inside a line cut to what its punctuation asks for, one level, exact word times."""
    import soundfile as sf
    parts, beats, words, spans, t = [], [None] * len(job["beats"]), [], [], 0.0
    for i, u in enumerate(units):
        k = takes[u["key"]]
        x, ws = ear.tight(k["wav"], SR, u["text"], k["words"], job.get("pauses") or {})
        x = ear.even(x, SR, u["text"], ws)
        x, ws = ear.faster(x, SR, ws, u["speed"] * job.get("speed", 1.0))
        if u["voice"].get("lowpass"):
            x = behind(x, float(u["voice"]["lowpass"]))
        x = leveled(cleaned(x, SR), SR, job.get("level_db") or TARGET_DB, offset_of(u["level"]))
        if u["lead"]:
            parts.append(np.zeros(int(SR * u["lead"]), dtype="float32"))
            t += u["lead"]
        said, pos = [{"text": w, "start": round(t + a, 3), "end": round(t + b, 3)} for w, (a, b) in zip(u["text"].split(), ws)], 0
        for b, piece in u["parts"]:
            mine = said[pos:pos + len(piece.split())]
            pos += len(mine)
            words += mine
            if beats[b] is None:
                beats[b] = {"start": mine[0]["start"], "end": mine[-1]["end"], "match": round(k["text"], 3)}
            else:
                beats[b].update(end=mine[-1]["end"], match=min(beats[b]["match"], round(k["text"], 3)))
        dur = len(x) / SR
        if len(u["parts"]) == 1 and u["parts"][0][1] == job["beats"][u["parts"][0][0]]["text"]:
            beats[u["parts"][0][0]].update(start=round(t, 3), end=round(t + dur, 3))
        parts.append(x.astype("float32"))
        spans.append({"start": round(t, 3), "end": round(t + dur, 3), "speaker": u["speaker"], "level": u["level"], "text": u["text"],
                      "heard": u["text"] if k["text"] > 0.995 else k["heard"], "like": round(k["like"], 2), "range": round(k["range"], 1),
                      "beat": u["parts"][0][0], "match": round(k["text"], 3), "tries": k.get("tries"),
                      "doubt": [u["text"].split()[int(w)] for w, m in k.get("stress", {}).items() if m < WRONG and int(w) < len(u["text"].split())]})
        t += dur
        if i < len(units) - 1:
            parts.append(np.zeros(int(SR * u["gap"]), dtype="float32"))
            t += u["gap"]
        print(f"line {i + 1}{' [' + u['speaker'] + ']' if u['speaker'] else ''}: {dur:.2f} s, words {k['text']:.2f}, voice {k['like']:.2f}, "
              f"melody {k['range']:.0f} semitones", flush=True)
    sf.write(job["out_wav"], np.concatenate(parts), SR)
    Path(job["out_json"]).write_text(json.dumps({"duration": round(t, 3), "beats": beats, "words": words, "spans": spans,
                                                 "clock": takes["clock"]}, ensure_ascii=False, indent=1), encoding="utf-8")


def work(paths: list[str]) -> list[str]:
    """Voices the episodes; the log of every one. Those with the same settings are said together: long handfuls of like lines are faster."""
    jobs = [json.loads(Path(p).read_text(encoding="utf-8")) for p in paths]
    groups: dict[str, list[int]] = {}
    for i, j in enumerate(jobs):
        groups.setdefault(json.dumps([j.get(k) for k in ("home", "takes", "rounds", "batch", "seed", "cache", "stress_check")]), []).append(i)
    logs = [""] * len(jobs)
    for g in groups.values():
        part, both = [(i, jobs[i], units_of(jobs[i])) for i in g], io.StringIO()
        with contextlib.redirect_stdout(both):
            takes = voiced([u for _, _, us in part for u in us], part[0][1], part[0][1].get("cache", True))
        c, n = takes["clock"], sum(len(us) for _, _, us in part)
        for i, j, us in part:
            mine = io.StringIO()
            with contextlib.redirect_stdout(mine):
                assemble(j, us, takes)
            logs[i] = (both.getvalue() + mine.getvalue() + f"time: synthesis {c['say']:.0f} s, listening {c['listen']:.0f} s, stresses {c['stress']:.0f} s; "
                       f"{c['takes']} takes for {n} lines, {c['cached']} lines from the cache\n")
    return logs


def main() -> None:
    try:
        if "--serve" in sys.argv:
            here = Path(__file__).resolve().parent
            return gpu_queue.serve(work, lambda: _CARD and _CARD.park(), many=max(1, int(os.environ.get("VC_VOICE_EPISODES") or 4)),
                                   watch=[here / f for f in ("qwen_say.py", "voice_ear.py", "voice_stress.py", "stress_refs.py", "gpu_queue.py",
                                                             "loudness.py", "espeech_tts.py")])
        paths = [p for p in sys.argv[1:] if not p.startswith("--")]
        many = max(1, int(os.environ.get("VC_VOICE_EPISODES") or 4))         # episodes voiced in one go
        with gpu_queue.card():
            for i in range(0, len(paths), many):
                for p, log in zip(paths[i:i + many], work(paths[i:i + many])):
                    print(log, end="", flush=True)
                    if "--jobs" in sys.argv:
                        print(f"JOB DONE {p}", flush=True)
    finally:
        if _CARD:
            _CARD.close()


if __name__ == "__main__":
    main()
