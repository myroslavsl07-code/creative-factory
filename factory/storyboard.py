"""Storyboard: the universal input of the renderer.

A storyboard is a short video written scene by scene: what is said, what is on screen.
Whoever writes it — a person, an LLM, the planner/storyboarder agents, or the product template
flow — the renderer, QA and report are the same. Format: storyboards/README.md.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from . import costs, loudness, project, report, script
from .common import load_config, load_yaml, write_json
from .scenes import templates

KINDS = {"host": "avatar", "avatar": "avatar", "screen": "screen", "product": "product"}


def load(path: Path | str) -> dict:
    sb = load_yaml(path)
    pdir = project.for_path(path)
    for key in ("id", "scenes"):
        if key not in sb:
            raise ValueError(f"{path}: storyboard needs '{key}'")
    known = set(templates(project.scene_dirs(pdir)))
    for i, sc in enumerate(sb["scenes"]):
        if sc.get("kind") not in KINDS:
            raise ValueError(f"scene {i + 1}: kind must be one of {sorted(KINDS)}")
        if not sc.get("text", "").strip():
            raise ValueError(f"scene {i + 1}: empty voice-over text")
        if KINDS[sc["kind"]] == "screen":
            tpl = (sc.get("visual") or {}).get("template")
            if tpl not in known:
                raise ValueError(f"scene {i + 1}: visual.template {tpl!r} not in {sorted(known)}")
    if pdir:
        sb["_speakers"] = sorted((project.load(pdir).get("voice") or {}).get("speakers") or {})
    if pdir and (project.load(pdir).get("rules") or {}):
        sb["_rules"] = project.load(pdir)["rules"]   # the project's own limits over library/rules.yaml
    return sb


def _strings(obj) -> list[str]:
    if isinstance(obj, str):
        return [obj]
    if isinstance(obj, dict):
        return [s for v in obj.values() for s in _strings(v)]
    if isinstance(obj, list):
        return [s for v in obj for s in _strings(v)]
    return []


def to_variant(sb: dict) -> dict:
    beats = [{"role": f"scene{i + 1}", "kind": KINDS[sc["kind"]], "text": sc["text"].strip(),
              **({"visual": sc["visual"]} if sc.get("visual") else {}),
              # a cloned voice can slow a line down (a weighty hook) or hold a pause after it
              **{k: sc[k] for k in ("voice_speed", "pause_after", "voice_group", "voice_pause_before", "voice_trim", "voice_text", "speaker", "says", "voice_level") if k in sc}}
             for i, sc in enumerate(sb["scenes"])]
    return {"id": "v01", "hook_id": "storyboard", "hook_type": sb.get("hook_type", "storyboard"),
            "format": sb.get("format", "storyboard"), "beats": beats, "avatar": sb.get("hero", "default"),
            "cta_id": "storyboard", "cta_card": "", "endcard": False, "hold_sec": sb.get("hold_sec", 1.5),
            "hook_title": sb.get("hook_title", True), "theme": sb.get("theme"),
            "scene_dirs": sb.get("_scene_dirs", []),
            **({"voice": sb["_voice"]} if sb.get("_voice") else {}),
            **({"rules": sb["_rules"]} if sb.get("_rules") else {})}


def lint(variant: dict, sb: dict) -> dict:
    facts = {"facts": sb.get("facts", [])}
    result = script.lint(variant, facts)
    # On-screen text obeys the same rule as the voice-over: every number must be a stated fact.
    known = script._numbers_in_brief(facts)
    for beat in variant["beats"]:
        for s in _strings(beat.get("visual", {}).get("params", {})):
            for num in re.findall(r"\d+(?:[.,]\d+)?", s):
                if num not in known:
                    result["issues"].append(f"{beat['role']}: число {num} на екрані відсутнє у facts")
    for beat in variant["beats"]:        # digits in the TTS spelling are numbers too (spelled-out words are fine)
        for num in re.findall(r"\d+(?:[.,]\d+)?", beat.get("voice_text") or ""):
            if num not in known:
                result["issues"].append(f"{beat['role']}: число {num} у voice_text відсутнє у facts")
    for beat in variant["beats"]:        # who speaks: only the project's characters, only their own words
        spoken = beat.get("voice_text") or beat["text"]
        for who, phrase in [(beat.get("speaker"), None)] + [(s.get("speaker"), s.get("text", "")) for s in beat.get("says") or []]:
            if who and who not in (sb.get("_speakers") or []):
                result["issues"].append(f"{beat['role']}: голос «{who}» не описан в voice.speakers проекта")
            if phrase is not None and phrase not in spoken:
                result["issues"].append(f"{beat['role']}: says «{phrase}» — такой фразы нет в тексте голоса сцены")
        for level in [beat.get("voice_level")] + [s.get("level") for s in beat.get("says") or []]:
            try:
                loudness.offset_of(level)
            except ValueError as e:
                result["issues"].append(f"{beat['role']}: {e}")
    result["ok"] = not result["issues"]
    return result


def plan(path: Path | str, draft: bool = False) -> Path:
    """Plan a run of a storyboard. draft=True voices it with the project's `voice.draft` (the free local
    voice, e.g. espeech) instead of its final voice, without touching project.yaml."""
    cfg = load_config()
    sb = load(path)
    pdir = project.for_path(path)
    if pdir:
        # a project's storyboard uses the project's theme unless it names another, and its own scenes
        if not sb.get("theme") and project.theme_path(pdir):
            sb["theme"] = str(project.theme_path(pdir))
        sb["_scene_dirs"] = [str(d) for d in project.scene_dirs(pdir)[:-1]]
        voice_cfg = project.load(pdir).get("voice") or {}
        if draft:
            if not voice_cfg.get("draft"):
                raise ValueError("--draft: project.yaml has no voice.draft (e.g. {engine: espeech, ref: ...})")
            voice_cfg = {**{k: v for k, v in voice_cfg.items() if k != "draft"}, **voice_cfg["draft"]}
        if voice_cfg.get("engine") in ("espeech", "elevenlabs"):   # the project's own voice
            sb["_voice"] = {**voice_cfg, **({"max_gap": sb["voice_max_gap"]} if sb.get("voice_max_gap") else {}), "_project_dir": str(pdir),
                            "language": project.load(pdir).get("language", "uk")}
    elif draft:
        raise ValueError("--draft needs a storyboard inside a project (projects/<slug>/...) with voice.draft")
    variant = to_variant(sb)
    variant["lint"] = lint(variant, sb)
    run_dir = project.runs_dir(pdir) / f"{dt.datetime.now():%Y-%m-%d_%H%M%S}_{sb['id']}"
    run_dir.mkdir(parents=True, exist_ok=True)
    brief = {"id": sb["id"], "product": sb.get("title", sb["id"]), "_photos": [], "_clips": []}
    est = costs.estimate([variant], cfg, "manual")
    write_json(run_dir / "plan.json", {"storyboard_path": str(Path(path).resolve()), "brief": brief,
                                       "writer": {"writer": "storyboard"}, "variants": [variant], "estimate": est})
    (run_dir / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
    (run_dir / "scripts.md").write_text(report.storyboard_md(sb, variant, est), encoding="utf-8")
    return run_dir
