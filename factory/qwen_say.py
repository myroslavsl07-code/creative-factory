"""Voices that act: Qwen3-TTS (Alibaba, Apache-2.0) on the local graphics card, $0.

Runs in the engine's own environment (`voice.draft.home`, F:/qwen-tts: venv, VoiceDesign, Base), not in the
factory's. A hero is a short sample invented from a description (`assets/voices/<name>.wav` + `.yaml`); the
VoiceDesign model continues that sample and follows a direction in plain English («terrified, voice cracks»),
so every line is the same person in another mood:

    F:/qwen-tts/venv/Scripts/python factory/qwen_say.py --job job.json [--jobs a.json b.json ...]

A line is said several times. Whisper hears every take (are all the words there, when is each one said), the
voice print tells whether it is still the same person, the melody whether it is alive; the best take wins and is
kept in `.cache/draft_voice/qwen`. A line without a good take is said again, up to `rounds` times.
"""
from __future__ import annotations

import gc
import hashlib
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "factory"))
from espeech_tts import MODELS, plan_units                                    # noqa: E402  (HF_HOME, ffmpeg on PATH)

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")
import numpy as np                                                             # noqa: E402

import voice_ear as ear                                                        # noqa: E402
from loudness import TARGET_DB, cleaned, leveled, offset_of                    # noqa: E402

VERSION = 1                       # raise it when the way a take is made or chosen changes
CACHE = Path(os.environ.get("VC_VOICE_CACHE") or ROOT / ".cache" / "draft_voice") / "qwen"
SR = 24000
GOOD = {"text": 0.985, "like": 0.30}      # a take is good enough: every word heard, his own voice
FRAMES, SAMPLE = 1650, 140        # 12.5 frames are a second: what one handful may hold, how much of it a hero's sample takes
PLAIN = "Natural, lively, expressive, with clear rises and falls of the melody."


def say_key(u: dict, v: dict, job: dict) -> str:
    wav = Path(v["wav"])
    k = [VERSION, u["text"], u.get("direct") or "", v["text"], v.get("describe") or "", wav.stat().st_size, int(wav.stat().st_mtime),
         job.get("seed", 1), job.get("takes", 4), job.get("rounds", 3), u.get("stress") or ""]
    return hashlib.sha256(json.dumps(k, ensure_ascii=False).encode("utf-8")).hexdigest()[:24]


def frames_for(text: str) -> int:
    """the longest a line may be: about twice its usual length"""
    return int(12.5 * (len(text) / 7 + 4))


class Card:
    """What is on the graphics card: the voice model or Whisper, never both (8 GB)."""

    def __init__(self, home: Path):
        import torch
        self.home, self.torch, self.k, self.codes = home, torch, {}, {}
        torch.cuda.set_per_process_memory_fraction(0.70)     # a full card swaps into RAM and is ten times slower

    def drop(self, *names) -> None:
        for n in names:
            self.k.pop(n, None)
        gc.collect()
        self.torch.cuda.empty_cache()

    def voice(self):
        if "voice" not in self.k:
            self.drop("ear")
            from qwen_tts import Qwen3TTSModel
            w = Qwen3TTSModel.from_pretrained(str(self.home / "VoiceDesign"), device_map="cuda:0", dtype=self.torch.bfloat16,
                                              attn_implementation="sdpa")
            # this model was made to invent voices; given the codes of a sample it continues that voice, and still
            # obeys the direction. It has no slot for a voice print, so none is passed.
            w.model.generate_speaker_prompt = lambda p: [None] * len(p["ref_code"])
            self.k["voice"] = w
        return self.k["voice"]

    def ear(self):
        if "ear" not in self.k:
            self.drop("voice")
            from transformers import pipeline
            self.k["ear"] = pipeline("automatic-speech-recognition", model="openai/whisper-large-v3-turbo", device="cuda:0",
                                     dtype=self.torch.float16)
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

    def hear(self, x: np.ndarray) -> dict:
        import librosa
        r = self.ear()({"raw": librosa.resample(x, orig_sr=SR, target_sr=16000), "sampling_rate": 16000}, return_timestamps="word",
                       generate_kwargs={"language": "russian"})
        return {"text": r["text"].strip(), "chunks": [[c["text"].strip(), *c["timestamp"]] for c in r.get("chunks") or []]}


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


def voiced(units: list[dict], job: dict, use_cache: bool = True) -> dict:
    """{key: the chosen take} for every line. Each round says all the lines that have no good take yet."""
    done, todo, clock = {}, {}, {"say": 0.0, "listen": 0.0, "takes": 0, "cached": 0}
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
    card, best, n = Card(Path(job["home"])), {}, job.get("takes", 4)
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
            try:
                wavs = card.say(part, seed)
            except card.torch.cuda.OutOfMemoryError:
                card.torch.cuda.empty_cache()
                wavs = [card.say([q], seed)[0] for q in part]
            takes += [(q["u"], x) for q, x in zip(part, wavs) if len(x) > SR // 4]
        clock["say"] += time.monotonic() - t0
        clock["takes"] += len(items)
        t0 = time.monotonic()
        for u, x in takes:
            t = ear.judge(x, SR, u["text"], u["voice"], card.hear, card.prints())
            if u["key"] not in best or t["value"] > best[u["key"]]["value"]:
                best[u["key"]] = t
        clock["listen"] += time.monotonic() - t0
        for key in list(todo):
            t = best.get(key)
            if t and (r == job.get("rounds", 3) - 1 or (t["text"] >= GOOD["text"] and t["like"] >= GOOD["like"])):
                done[key] = t
                if use_cache:
                    save(key, t)
                del todo[key]
        print(f"round {r + 1}: {len(items)} takes, {len(todo)} lines left", flush=True)
    card.drop(*list(card.k))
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


def assemble(job: dict, units: list[dict], takes: dict) -> None:
    """The lines one after another: pauses inside a line cut to what its punctuation asks for, one level, exact word times."""
    import soundfile as sf
    parts, beats, words, spans, t = [], [None] * len(job["beats"]), [], [], 0.0
    for i, u in enumerate(units):
        k = takes[u["key"]]
        x, ws = ear.tight(k["wav"], SR, u["text"], k["words"], job.get("pauses") or {})
        x = ear.even(x, SR, u["text"], ws)
        x, ws = ear.faster(x, SR, ws, u["speed"] * job.get("speed", 1.0))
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
                      "heard": u["text"] if k["text"] > 0.995 else k["heard"], "like": round(k["like"], 2), "range": round(k["range"], 1)})
        t += dur
        if i < len(units) - 1:
            parts.append(np.zeros(int(SR * u["gap"]), dtype="float32"))
            t += u["gap"]
        print(f"line {i + 1}{' [' + u['speaker'] + ']' if u['speaker'] else ''}: {dur:.2f} s, words {k['text']:.2f}, voice {k['like']:.2f}, "
              f"melody {k['range']:.0f} semitones", flush=True)
    sf.write(job["out_wav"], np.concatenate(parts), SR)
    Path(job["out_json"]).write_text(json.dumps({"duration": round(t, 3), "beats": beats, "words": words, "spans": spans,
                                                 "clock": takes["clock"]}, ensure_ascii=False, indent=1), encoding="utf-8")


def main() -> None:
    paths = [p for p in sys.argv[1:] if not p.startswith("--")]
    jobs = [json.loads(Path(p).read_text(encoding="utf-8")) for p in paths]
    many = max(1, int(os.environ.get("VC_VOICE_EPISODES") or 4))         # episodes voiced in one go: longer batches of like lines are faster
    for i in range(0, len(jobs), many):
        part = [(p, j, units_of(j)) for p, j in zip(paths[i:i + many], jobs[i:i + many])]
        takes = voiced([u for _, _, us in part for u in us], part[0][1], part[0][1].get("cache", True))
        c = takes["clock"]
        for p, j, us in part:
            assemble(j, us, takes)
            if "--jobs" in sys.argv:
                print(f"JOB DONE {p}", flush=True)
        n = sum(len(us) for _, _, us in part)
        print(f"time: synthesis {c['say']:.0f} s, listening {c['listen']:.0f} s; {c['takes']} takes for {n} lines, {c['cached']} lines from the cache", flush=True)


if __name__ == "__main__":
    main()
