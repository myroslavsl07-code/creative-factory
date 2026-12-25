"""`factory voice EP/storyboard.yaml --draft`: voice every line with the project's free draft voice, no picture.

The free voice keeps every chosen take in `.cache/draft_voice` (factory/espeech_tts.py: `take_key`), so the
lines can be voiced while the scenes are still being drawn: the later `make --draft` finds every line in the
cache and its voice step takes about a second. The beats and the voice settings are built exactly as
`storyboard.plan(path, draft=True)` builds them and voiced by the same `espeech_voice.synthesize`, so the
cache keys are the same ones (tests/test_prewarm.py compares the two). No run folder is made.
"""
from __future__ import annotations

import re
import tempfile
from pathlib import Path

from . import espeech_voice, project, qwen_voice, storyboard
from .common import library


def variant_for(path: Path | str) -> dict:
    """The variant `make --draft` would plan for this storyboard: its beats and its draft voice.
    Mirrors the voice part of storyboard.plan(draft=True) without making a run folder."""
    sb = storyboard.load(path)
    pdir = project.for_path(path)
    if not pdir:
        raise ValueError("--draft needs a storyboard inside a project (projects/<slug>/...) with voice.draft")
    proj = project.load(pdir)
    voice_cfg = proj.get("voice") or {}
    if not voice_cfg.get("draft"):
        raise ValueError("--draft: project.yaml has no voice.draft (e.g. {engine: espeech, ref: ...})")
    voice_cfg = {**{k: v for k, v in voice_cfg.items() if k != "draft"}, **voice_cfg["draft"]}
    if voice_cfg.get("engine") in ("espeech", "qwen", "elevenlabs"):
        sb["_voice"] = {**voice_cfg, **({"max_gap": sb["voice_max_gap"]} if sb.get("voice_max_gap") else {}),
                        "_project_dir": str(pdir), "language": proj.get("language", "uk")}
    return storyboard.to_variant(sb)


def run(path: Path | str) -> dict:
    """Voice the storyboard's lines into the take cache. Returns {lines, cached, voiced, duration, seconds,
    weak: [(scene, match)], limit}. Raises ValueError / RuntimeError with a plain reason."""
    import time
    variant = variant_for(path)
    voice = variant.get("voice") or {}
    if voice.get("engine") not in ("espeech", "qwen"):
        raise ValueError(f"the draft voice of this project is «{voice.get('engine') or 'the shared local voice'}»: only the espeech "
                         f"draft keeps a take cache, there is nothing to pre-warm")
    rules = {**library("rules"), **(variant.get("rules") or {})}
    t0 = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="voice_warm_") as tmp:
        tl = (qwen_voice if voice["engine"] == "qwen" else espeech_voice).synthesize(variant["beats"], Path(tmp), voice)
        log = (Path(tmp) / "voice_log.txt").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"(\d+) takes for (\d+) lines, (\d+) lines from the cache", log)
    takes, lines, cached = (int(x) for x in m.groups()) if m else (0, len(variant["beats"]), 0)
    low = float(rules.get("min_voice_similarity", 0.7))
    return {"lines": lines, "cached": cached, "voiced": lines - cached, "takes": takes, "duration": tl["duration"],
            "seconds": round(time.monotonic() - t0, 1), "limit": rules.get("max_duration_sec"),
            "share": rules.get("draft_max_share", 0.93), "hold": float(variant.get("hold_sec", 0.0)),
            "weak": [(i + 1, mt) for i, mt in enumerate(tl.get("matches") or []) if mt < low]}


def run_many(paths: list[Path]) -> list[dict]:
    """The voice stage of many episodes at once (the qwen voice only): all of them stand in the line to the graphics card, the picture is not
    touched. Every episode gets `voice/` beside its storyboard: voice.wav, voice_words.json (the time of every word, what was heard in every line),
    timeline.json (what the scenes and the captions read), voice_log.txt. Yields the numbers of every episode as soon as it is ready."""
    import json
    jobs, plans = {}, {}
    for p in map(Path, paths):                                       # a hero without a voice is told before the card is asked for anything
        v = plans[p] = variant_for(p)
        voice = v.get("voice") or {}
        if voice.get("engine") != "qwen":
            raise ValueError(f"{p}: many episodes at once are for the qwen voice, this one has «{voice.get('engine')}»")
        gone = qwen_voice.missing(v["beats"], voice)
        if gone:
            raise ValueError(f"{p.parent.name}: " + "; ".join(gone))
    for p, v in plans.items():
        d = p.parent / "voice"
        d.mkdir(exist_ok=True)
        jobs[qwen_voice.job_of(v["beats"], d, v["voice"])] = p
    for j, res in qwen_voice.spoken(list(jobs), next(iter(plans.values()))["voice"]) if jobs else ():
        p, d = jobs[j], j.parent
        (d / "voice_log.txt").write_text(res["log"], encoding="utf-8")
        if not res["ok"]:
            yield {"episode": p.parent.name, "error": res["log"].strip()[-600:]}
            continue
        said = json.loads((d / "voice_words.json").read_text(encoding="utf-8"))
        v = plans[p]
        (d / "timeline.json").write_text(json.dumps(espeech_voice.timeline_of(v["beats"], said, "qwen"), ensure_ascii=False, indent=1), encoding="utf-8")
        n, S = v["voice"].get("takes", 4), said["spans"]
        yield {"episode": p.parent.name, "sec": round(said["duration"] + float(v.get("hold_sec", 0.0)), 1), "lines": len(S),
               "again": [s for s in S if (s.get("tries") or 0) > n], "misheard": [s for s in S if s["match"] < 0.985],
               "doubt": [s for s in S if s["doubt"]]}


def row(r: dict) -> str:
    if r.get("error"):
        return f"{r['episode']}: FAILED: {r['error']}"
    out = [f"{r['episode']}: {r['sec']} s, {r['lines']} lines, {len(r['again'])} said again, {len(r['misheard'])} misheard, {len(r['doubt'])} with a doubtful stress"]
    out += [f"  scene {s['beat'] + 1} [{s['speaker'] or 'narrator'}] «{s['text']}» is heard as «{s['heard']}» ({s['match']:.0%})" for s in r["misheard"]]
    out += [f"  scene {s['beat'] + 1} [{s['speaker'] or 'narrator'}] «{s['text']}»: stress of {', '.join(s['doubt'])}" for s in r["doubt"]]
    return "\n".join(out)


def report(res: dict) -> str:
    rows = [f"voice: {res['lines']} lines in {res['seconds']} s: {res['voiced']} voiced now ({res['takes']} takes), "
            f"{res['cached']} lines from the cache; `make --draft` will take all of them from the cache"]
    total = res["duration"] + res["hold"]
    rows.append(f"voice: the draft runs {total:.1f} s" + (f" (limit {res['limit']} s)" if res["limit"] else ""))
    if res["limit"] and total > res["limit"] * res["share"]:
        rows.append(f"  ! longer than {res['share']:.0%} of the limit ({res['limit'] * res['share']:.0f} s): the paid voice runs ~6% longer, "
                    f"the final may not fit")
    for scene, match in res["weak"]:
        rows.append(f"  ! scene {scene}: the voice is heard only {match:.0%} like its text: reword the line or write `voice_text`")
    return "\n".join(rows)
