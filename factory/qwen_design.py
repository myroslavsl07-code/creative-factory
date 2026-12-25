"""A voice for a hero out of one description: `python -m factory new-voice voices/*.yaml --out DIR [--put PROJECT/assets/voices]`.

    text: "Стой! Куда побежал? Давай ещё раз!"          # what the sample says: 5-12 s, ends with a statement (a question can stop the model)
    describe: "A 19-year-old young woman, bright husky mezzo..."     # who he is, in English
    pitch: [170, 260]                                    # optional: where the voice should lie, Hz

Runs in the engine's own environment, like qwen_say.py, and waits for the graphics card like everybody. Every hero gets several samples
(DIR/<name>/<name>_1.wav ...). Whisper hears whether the words are clear, voice_stress.py whether the stresses are right; the noise in the
pauses, the pitch, the melody and how near the voice is to the other voices of the project are measured; the winner has to continue himself in
a new line before he is taken (`--put`: <name>.wav, .yaml, .npz). Nothing is written over: a hero who has a voice keeps it.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gpu_queue                                                                # noqa: E402
import qwen_say as say                                                          # noqa: E402
import voice_ear as ear                                                         # noqa: E402

SR = say.SR
QUIET, NEAR = 38.0, 0.60         # dB from the speech down to the noise of the pauses; how like another hero (-1..1) is too like (`near` in his yaml for less)
CLEAR = 0.98                     # the words of a sample: one letter heard another way («малый» for «малой») is no fault
TRY = "Подожди, я сейчас всё объясню. Только, пожалуйста, не смейся."


def noise(x: np.ndarray) -> float:
    """dB between the speech and the quietest tenth of a second inside it (pauses): a hiss or a hum makes it small."""
    e = ear.loud(x, SR)
    e = np.convolve(e, np.ones(10) / 10, "valid") if len(e) > 20 else e
    return float(np.percentile(e, 90) - np.percentile(e, 3))


def measure(card: say.Card, heroes: dict, takes: list[dict], mean: np.ndarray) -> None:
    """Fills every take {name, wav} with what can be heard and measured."""
    for t, h in zip(takes, card.hear([t["wav"] for t in takes])):
        y = heroes[t["name"]]
        sc, heard = ear.text_score(y["text"], h["text"])
        t.update(text=round(float(sc), 3), heard=heard, words=ear.words(y["text"], h["chunks"], t["wav"], SR), noise=round(noise(t["wav"]), 1),
                 sec=round(len(t["wav"]) / SR, 2), print=card.prints()(t["wav"]), **ear.melody(t["wav"], SR))
    units = [{"text": y["text"], "stress": y.get("stress")} for y in heroes.values()]
    check = say.Stress(card, units)
    if check.why:
        print(f"stresses are NOT checked: {check.why}", flush=True)
    else:
        check.look([({"text": heroes[t["name"]]["text"], "stress": heroes[t["name"]].get("stress")}, t) for t in takes])


def faults(t: dict, y: dict, taken: dict, mean: np.ndarray) -> list[str]:
    out = []
    if t["text"] < CLEAR:
        out.append(f"words {t['text']:.2f}: «{t['heard']}»")
    if not say.right(t):
        W = y["text"].split()
        out.append("stress: " + ", ".join(W[int(i)] for i, m in t["stress"].items() if m < say.WRONG))
    if t["noise"] < QUIET:
        out.append(f"noise {t['noise']:.0f} dB")
    lo, hi = y.get("pitch") or (0, 9999)
    if not lo <= t["pitch"] <= hi:
        out.append(f"pitch {t['pitch']:.0f} Hz, wanted {lo}-{hi}")
    n, v = nearest(t, taken, mean)
    if v > y.get("near", NEAR):
        out.append(f"like {n} ({v:.2f})")
    return out


def nearest(t: dict, taken: dict, mean: np.ndarray) -> tuple[str, float]:
    return max(((n, float(ear._unit(t["print"], mean) @ ear._unit(p, mean))) for n, p in taken.items()), key=lambda q: q[1], default=("", -1.0))


def rank(t: dict, taken: dict, mean: np.ndarray) -> float:
    """Among samples without a fault: alive, clean, unlike the others."""
    return 0.07 * min(t["range"], 17) + 0.01 * min(t["noise"], 60) - 1.5 * max(0.0, nearest(t, taken, mean)[1]) + 10 * min(0.0, t["text"] - 1)


def main() -> None:
    import soundfile as sf
    import yaml
    ap = argparse.ArgumentParser()
    ap.add_argument("yaml", nargs="+", type=Path)
    ap.add_argument("--home", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--put", type=Path, help="the project's assets/voices: the winners go there, the voices there are the ones not to be like")
    ap.add_argument("--takes", type=int, default=3)
    ap.add_argument("--rounds", type=int, default=3, help="more samples for a hero whose samples all have a fault")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--pick", nargs="*", default=[], help="samples chosen by ear (ding_13.wav): they win whatever was measured")
    a = ap.parse_args()
    heroes = {f.stem: yaml.safe_load(f.read_text(encoding="utf-8-sig")) for f in a.yaml}
    have = {f.stem: np.load(f) for f in sorted(a.put.glob("*.npz"))} if a.put else {}
    heroes = {n: y for n, y in heroes.items() if not (a.put and (a.put / f"{n}.wav").exists())}
    asks = [n for n, y in heroes.items() if y["text"].rstrip(' »"').endswith("?")]
    if asks:
        raise SystemExit(f"{', '.join(asks)}: the text ends with a question, the model can stop at once on such a sample. Add a statement at the end")
    mean = next((z["mean"] for z in have.values()), None)
    taken, won, pool = {n: z["own"] for n, z in have.items()}, {}, {n: [] for n in heroes}
    if mean is None:
        mean = np.zeros(2048, dtype="float32")
    with gpu_queue.card():
        card = say.the_card(a.home)
        old = [{"name": n, "file": f.name, "wav": sf.read(str(f), dtype="float32")[0]} for n in heroes for f in sorted((a.out / n).glob(f"{n}_*.wav"))]
        for r in range(a.rounds):
            todo, t0 = [n for n in heroes if n not in won], time.monotonic()
            if not todo:
                break
            new = old or invent(card, {n: heroes[n] for n in todo}, a.takes, a.seed * 1000 + r * 100 + sum(map(len, pool.values())))     # samples of a run that was broken off count
            old = []
            for t in new:
                (a.out / t["name"]).mkdir(parents=True, exist_ok=True)
                pool[t["name"]].append(t)
                if "file" not in t:
                    t["file"] = f"{t['name']}_{len(pool[t['name']])}.wav"
                    sf.write(str(a.out / t["name"] / t["file"]), t["wav"], SR, subtype="PCM_16")
            measure(card, heroes, new, mean)
            for n in todo:
                good = sorted((t for t in pool[n] if t["file"] in a.pick or not (a.pick or faults(t, heroes[n], taken, mean))), key=lambda t: -rank(t, taken, mean))
                for t in good:                                                  # can he go on as himself?
                    f = a.out / n / t["file"]
                    x = card.say([{"text": TRY, "instruct": say.PLAIN, "voice": {"wav": str(f), "text": heroes[n]["text"]}}] * 2, 5)
                    t["goes_on"] = max(round(float(ear._unit(card.prints()(y), mean) @ ear._unit(t["print"], mean)), 2) for y in x)
                    if t["goes_on"] >= say.GOOD["like"]:
                        won[n], taken[n] = t, t["print"]
                        if a.put:
                            put(a.put, n, f, next(y for y in a.yaml if y.stem == n), mean, t["print"])
                        break
            print(f"round {r + 1}: {len(new)} samples in {time.monotonic() - t0:.0f} s, without a voice yet: {', '.join(n for n in heroes if n not in won) or 'nobody'}", flush=True)
            report(a.out, heroes, pool, won, taken, mean)
        card.close()


def invent(card: say.Card, heroes: dict, takes: int, seed: int) -> list[dict]:
    """`takes` samples of every hero, all different."""
    out, torch = [], card.torch
    for k in range(takes):
        part = sorted(heroes, key=lambda n: len(heroes[n]["text"]))
        for i in range(0, len(part), 4):
            q, w = part[i:i + 4], card.voice()
            torch.manual_seed(seed + k * 10 + i // 4)
            torch.cuda.manual_seed_all(seed + k * 10 + i // 4)
            with torch.inference_mode():
                codes, _ = w.model.generate(input_ids=[w._tokenize_texts([w._build_assistant_text(heroes[n]["text"])])[0] for n in q],
                                            instruct_ids=[w._tokenize_texts([w._build_instruct_text(heroes[n]["describe"])])[0] for n in q],
                                            languages=["Russian"] * len(q), non_streaming_mode=True,
                                            **{**w._merge_generate_kwargs(), "max_new_tokens": max(say.frames_for(heroes[n]["text"]) for n in q)})
                wavs = [w.model.speech_tokenizer.decode([{"audio_codes": c}])[0][0] for c in codes]       # one by one: it fills the card
            torch.cuda.empty_cache()
            out += [{"name": n, "wav": np.asarray(x, dtype="float32"), "seed": seed + k * 10 + i // 4} for n, x in zip(q, wavs) if len(x) > SR]
    return out


def put(folder: Path, name: str, wav: Path, yml: Path, mean, own) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / f"{name}.wav").exists():
        raise SystemExit(f"{folder / name}.wav is there already")
    np.savez(folder / f"{name}.npz", mean=mean, own=own)
    shutil.copyfile(yml, folder / f"{name}.yaml")
    shutil.copyfile(wav, folder / f"{name}.wav")


def report(out: Path, heroes: dict, pool: dict, won: dict, taken: dict, mean) -> None:
    rep = json.loads((out / "report.json").read_text(encoding="utf-8")) if (out / "report.json").exists() else {}
    for n in heroes:
        other = {k: v for k, v in taken.items() if k != n}
        rep[n] = {"chosen": won[n]["file"] if n in won else None, "samples": [
            {**{k: t.get(k) for k in ("file", "sec", "text", "heard", "noise", "goes_on", "stress", "seed")}, "pitch": round(t["pitch"]), "range": round(t["range"], 1),
             "nearest": [q if isinstance(q, str) else round(q, 2) for q in nearest(t, other, mean)], "faults": faults(t, heroes[n], other, mean)} for t in pool[n]]}
        for t in rep[n]["samples"]:
            print(f"{'*' if t['file'] == rep[n]['chosen'] else ' '} {t['file']}: {t['sec']} s, words {t['text']}, {t['pitch']} Hz, melody {t['range']}, noise -{t['noise']} dB, "
                  f"nearest {t['nearest']}, goes on {t['goes_on']}; {'; '.join(t['faults']) or 'ok'}", flush=True)
    (out / "report.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
