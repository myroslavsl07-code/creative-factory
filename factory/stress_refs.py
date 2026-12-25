"""Samples for the stress check (voice_stress.py): every line said by the obedient ESpeech voice with the right stress and with the wrong ones.

Runs in .venv-tts and lives as long as the program that started it (qwen_say.py): one request a line on stdin, one answer a line on stdout,
the model stays in the memory of the computer between them and leaves the graphics card.

    {"dir": folder, "voices": [wav, ...], "lines": [{"key", "text", "marked"?}]}  ->  REFS {"made": n, "sec": s}
    folder/<key>/ref.json: {"text", "marked", "samples": [{"file", "stress": [...]}]}
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import voice_stress as vs                                                       # noqa: E402

STEPS, SPEED = 16, 0.9
FRAMES = 9000                     # how much of sound (the sample and the line, 94 frames a second) goes through the card at once


def say(tts, ref: str, texts: list[str]) -> list:
    """The lines in one voice, many at once: what f5_tts.infer_process does with one line, only with a batch."""
    import torchaudio
    from f5_tts.model.utils import convert_char_to_pinyin
    torch = tts.torch
    path, said = tts.sample(ref)
    x, sr = torchaudio.load(path)
    x = x.mean(0, keepdim=True)
    x = x * max(1.0, 0.1 / float(x.square().mean().sqrt()))
    if sr != 24000:
        x = torchaudio.transforms.Resample(sr, 24000)(x)
    if len(said[-1].encode("utf-8")) == 1:
        said += " "
    x, n, bytes_ = x.to(tts.device), x.shape[-1] // 256, lambda q: len(q.encode("utf-8"))
    long = [n + int(n / bytes_(said) * bytes_(q) / (SPEED * 0.3 if bytes_(q) < 10 else SPEED)) for q in texts]
    order, out, i = sorted(range(len(texts)), key=lambda k: long[k]), [None] * len(texts), 0
    while i < len(order):
        b = 1
        while i + b < len(order) and (b + 1) * long[order[i + b]] <= FRAMES:
            b += 1
        part = order[i:i + b]
        i += b
        torch.manual_seed(7 + i)
        with torch.inference_mode():
            mel, _ = tts.model.sample(cond=x.expand(b, -1), text=convert_char_to_pinyin([said + texts[k] for k in part]),
                                      duration=torch.tensor([long[k] for k in part], device=tts.device), steps=STEPS, cfg_strength=2.0, sway_sampling_coef=-1)
            for j, k in enumerate(part):
                out[k] = tts.vocoder.decode(mel[j:j + 1, n:long[k]].float().permute(0, 2, 1)).squeeze().cpu().numpy()
    return out


def make(tts, req: dict) -> int:
    import soundfile as sf
    todo, refs = [], {}
    for ln in req["lines"]:
        d = Path(req["dir"]) / ln["key"]
        if (d / "ref.json").exists() or d in refs:
            continue
        marked = ln.get("marked") or tts.acc.process_all(ln["text"])
        if len(marked.split()) != len(ln["text"].split()):                     # the accent model glued or split something: nothing to compare with
            marked = ln["text"]
        refs[d] = {"text": ln["text"], "marked": marked, "samples": []}
        for j, v in enumerate(vs.variants(marked) if vs.checked(marked) else []):
            todo += [(d, f"{j}{s}", v) for s in range(2 if j == 0 else 1)]
    for vi, ref in enumerate(req["voices"]):
        for (d, name, v), x in zip(todo, say(tts, ref, [v["said"] for _, _, v in todo]) if todo else []):
            d.mkdir(parents=True, exist_ok=True)
            f = f"{'ABCD'[vi]}{name}.wav"
            sf.write(str(d / f), x, 24000)
            refs[d]["samples"].append({"file": f, "stress": v["stress"]})
    for d, r in refs.items():
        d.mkdir(parents=True, exist_ok=True)
        (d / "ref.tmp").write_text(json.dumps(r, ensure_ascii=False), encoding="utf-8")
        os.replace(d / "ref.tmp", d / "ref.json")                              # last: a folder without it is made again
    return len(todo) * len(req["voices"])


def main() -> None:
    import espeech_tts as et
    tts = None
    for line in sys.stdin:
        if not line.strip():
            continue
        t0, req = time.monotonic(), json.loads(line)
        try:
            if tts is None:
                tts = et.Synth(Path(req["voices"][0]), STEPS)
            tts.model.to(tts.device)
            tts.vocoder.to(tts.device)
            res = {"made": make(tts, req), "sec": round(time.monotonic() - t0, 1)}
            tts.model.to("cpu")
            tts.vocoder.to("cpu")
            tts.torch.cuda.empty_cache()
        except Exception as e:                                                  # noqa: BLE001 - the asker decides what to do without samples
            res = {"error": f"{type(e).__name__}: {e}"}
        print("REFS " + json.dumps(res, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
