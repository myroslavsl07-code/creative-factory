"""Voice tuning: short paid takes with different ElevenLabs settings, each measured by ear-proxies.

Nobody can listen for the agent, so every take gets the checks a listener would make:
- heard back by Whisper in the project's language (mumbling, a foreign accent, swallowed words);
- the language Whisper detects on its own and how sure it is (a "Russian with an accent" voice
  scores lower than a native one);
- pace in words per second and the longest pause inside the phrase (drawl, hesitations);
- words stretched or squashed against the take's own median per-letter time (a dragged or
  swallowed word is where wrong stress and glitches usually are);
- peak level (clipping).
The score ranks the takes; the user's ear has the last word. Files: projects/<slug>/voice_tests/.
"""
from __future__ import annotations

import base64
import datetime as dt
import json
import re
import statistics
from pathlib import Path

import numpy as np

from . import local_voice, project
from .common import load_config
from .voice import _beat_spans, _timeline, el_request


def _measure(audio: Path, text: str, al: dict, lang: str, cfg: dict) -> dict:
    tl = _timeline(*_beat_spans([{"text": text}]), al["character_start_times_seconds"],
                   al["character_end_times_seconds"], al["character_end_times_seconds"][-1])
    words = tl.get("words") or []
    heard = local_voice.listen(audio, text, cfg, lang)
    model = local_voice._whisper(cfg["voice"]["whisper_model"])
    _, info = model.transcribe(local_voice._load_16k(audio))            # no language forced
    pcm = local_voice._load_16k(audio)
    peak = float(np.abs(pcm).max()) if len(pcm) else 0.0
    gaps = [words[i + 1]["start"] - words[i]["end"] for i in range(len(words) - 1)]
    per_letter = [(w["end"] - w["start"]) / max(1, len(re.sub(r"\W", "", w["text"]))) for w in words]
    med = statistics.median(per_letter) if per_letter else 0
    # the last word of a sentence is naturally drawn out: only flag it when it is squashed
    odd = [w["text"] for w, p in zip(words, per_letter)
           if med and (p < 0.35 * med or (p > 2.2 * med and not re.search(r"[.!?…]$", w["text"])))]
    speech = (words[-1]["end"] - words[0]["start"]) if words else 0
    wps = len(words) / speech if speech else 0
    r = {"similarity": heard["similarity"], "heard": heard["heard"],
         "detected": info.language, "detected_p": round(float(info.language_probability), 3),
         "wps": round(wps, 2), "max_pause": round(max(gaps, default=0), 2), "odd_words": odd,
         "peak": round(peak, 3)}
    # 0..100: intelligibility first, then native-sounding, then even rhythm and sane pace
    score = 60 * r["similarity"] + 20 * (r["detected_p"] if r["detected"] == lang else 0)
    score += 10 * max(0, 1 - len(odd) / max(1, len(words)) * 4)
    score += 10 * max(0, 1 - abs(wps - 2.4) / 1.2) - (5 if peak > 0.99 else 0) - (5 if r["max_pause"] > 0.9 else 0)
    r["score"] = round(score, 1)
    return r


def run(project_slug: str, text: str, takes: list[dict]) -> Path:
    pdir = project.find(project_slug)
    proj = project.load(pdir)
    base = dict(proj.get("voice") or {})
    lang = proj.get("language", "uk")
    cfg = load_config()
    out = pdir / "voice_tests" / dt.datetime.now().strftime("%Y-%m-%d_%H%M%S")
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for i, take in enumerate(takes, 1):
        name = take.get("name") or f"t{i:02d}"
        vcfg = {**base, **{k: v for k, v in take.items() if k != "name"}}
        if "settings" in take:
            vcfg["settings"] = {**(base.get("settings") or {}), **take["settings"]}
        try:
            data = el_request(text, cfg, vcfg)
        except Exception as e:                      # a model may refuse timestamps or a setting
            rows.append({"name": name, "error": str(e)[:200], "score": -1, "settings": vcfg.get("settings") or {},
                         "model_id": vcfg.get("model_id") or cfg["voice"]["model_id"]})
            continue
        audio = out / f"{name}.mp3"
        audio.write_bytes(base64.b64decode(data["audio_base64"]))
        m = _measure(audio, text, data["alignment"], lang, cfg)
        rows.append({"name": name, "file": audio.name, "chars": len(text),
                     "model_id": vcfg.get("model_id") or cfg["voice"]["model_id"],
                     "settings": vcfg.get("settings") or {}, **m})
    rows.sort(key=lambda r: -r["score"])
    (out / "results.json").write_text(json.dumps({"text": text, "takes": rows}, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    return out


def table(out: Path) -> str:
    data = json.loads((out / "results.json").read_text(encoding="utf-8"))
    lines = [f"text: {data['text']}"]
    for r in data["takes"]:
        if "error" in r:
            lines.append(f"  ---  {r['name']:<14} ERROR {r['error']}")
            continue
        s = ", ".join(f"{k}={v}" for k, v in r["settings"].items())
        lines.append(f"{r['score']:5.1f}  {r['name']:<14} heard {r['similarity']:.0%}  lang {r['detected']} "
                     f"{r['detected_p']:.2f}  {r['wps']} w/s  pause {r['max_pause']}s  odd {r['odd_words']}  "
                     f"[{r['model_id']}; {s}]")
    return "\n".join(lines)
