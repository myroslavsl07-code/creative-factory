"""Storyboard: the universal input of the renderer.

A storyboard is a short video written scene by scene: what is said, what is on screen.
Whoever writes it — a person, an LLM, the planner/storyboarder agents, or the product template
flow — the renderer, QA and report are the same. Format: storyboards/README.md.
Event times may be tied to a spoken word (`{word: ...}`): factory/word_timing.py resolves them.
"""
from __future__ import annotations

import datetime as dt
import json
import re
from pathlib import Path

from . import costs, loudness, project, report, script, sfx, word_timing
from .common import library, load_config, load_yaml, write_json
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
    proj = project.load(pdir) if pdir else {}
    if pdir:
        sb["_project"] = str(pdir)          # where the scene sounds (assets/sfx) live
        sb["_speakers"] = sorted((proj.get("voice") or {}).get("speakers") or {})
    if proj.get("rules"):
        sb["_rules"] = dict(proj["rules"])           # the project's own limits over library/rules.yaml
    # What the linter needs to know about the project: language, how plates show numbers, the scene grid.
    theme = load_yaml(project.theme_path(pdir)) if pdir and project.theme_path(pdir) else {}
    style = (theme or {}).get("style") or {}
    height = load_config()["video"]["height"]
    sb["_lint"] = {"language": proj.get("language"), "numbers_on_plates": (proj.get("look") or {}).get("numbers_on_plates"),
                   "pixel": bool(style.get("pixel")), "frame_h": height,
                   "hero_name": sb.get("hero_name") or (proj.get("hero") or {}).get("name"),
                   "grid_h": round(height / (style.get("pixel_scale") or 1)) if style.get("pixel") else height}
    pace = project.tempo(pdir)
    if pace and "words_per_sec" not in (proj.get("rules") or {}):
        sb.setdefault("_rules", {})["words_per_sec"] = pace   # the tempo this project's voice really had
        sb["_lint"]["tempo_from_runs"] = pace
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
              **{k: sc[k] for k in ("voice_speed", "pause_after", "voice_group", "voice_pause_before", "voice_trim", "voice_text", "speaker", "says", "voice_level", "sfx") if k in sc}}
             for i, sc in enumerate(sb["scenes"])]
    return {"id": "v01", "hook_id": "storyboard", "hook_type": sb.get("hook_type", "storyboard"),
            "format": sb.get("format", "storyboard"), "beats": beats, "avatar": sb.get("hero", "default"),
            "cta_id": "storyboard", "cta_card": "", "endcard": False, "hold_sec": sb.get("hold_sec", 1.5),
            "hook_title": sb.get("hook_title", True), "theme": sb.get("theme"),
            "scene_dirs": sb.get("_scene_dirs", []),
            **({"project_dir": sb["_project"]} if sb.get("_project") else {}),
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
    result["issues"] += [f"sfx: {p}" for p in sfx.problems(variant)]
    # Events tied to a spoken word ({word: ...}, factory/word_timing.py): the word must be in the scene's line.
    wps = {**library("rules"), **(variant.get("rules") or {})}.get("words_per_sec") or 2.0
    timed = []
    for beat, sc in zip(variant["beats"], sb.get("scenes") or []):
        scene = {**beat, **({"sheet_t": sc["sheet_t"]} if "sheet_t" in sc else {})}
        errors: list[str] = []
        word_timing.resolve_estimated(scene, wps, errors=errors)
        result["issues"] += [f"{beat['role']}: {e}" for e in errors]
        timed.append(scene)
    result["warnings"] = _look_warnings(variant, sb, result)
    # a hint, one line for the whole storyboard: a time tuned by hand does not follow the voice
    by_hand = [(beat["role"], word_timing.hand_tuned(scene, word_timing.estimate_words(scene, wps)[1] + 1.0))
               for beat, scene in zip(variant["beats"], timed)]
    by_hand = [f"{role}: {', '.join(found)}" for role, found in by_hand if found]
    if by_hand:
        result["warnings"].append(f"event times set by hand in {len(by_hand)} scene(s) ({'; '.join(by_hand)}) — tie them to the "
                                  f"spoken word, e.g. flashT: {{word: \"...\"}} (docs/storyboard.md), so they follow the voice of every render")
    result["ok"] = not result["issues"]
    return result


def _plates(params, grid_h: int, frame_h: int) -> list[dict]:
    """Text plates of a scene by the params convention (docs/storyboard.md), each as
    {"texts": [...], "top": 0..1 | None, "bottom": 0..1 | None} (fractions of the frame height):
    - `plates: [{lines: [...], y: <top, scene-grid units>, lh: <line height, 16>}]`, drawn lh·lines + 8 tall;
    - `plate: "text"` with `plate_top: <frame pixels>`; any other `plate*` key holding text has no known place."""
    out: list[dict] = []
    if isinstance(params, list):
        return [p for v in params for p in _plates(v, grid_h, frame_h)]
    if not isinstance(params, dict):
        return out
    for key, val in params.items():
        if key == "plates" and isinstance(val, list):
            for pl in val:
                if not isinstance(pl, dict):
                    continue
                texts = _strings(pl.get("lines", pl.get("text", [])))
                top = bottom = None
                if isinstance(pl.get("y"), (int, float)) and texts:
                    top = pl["y"] / grid_h
                    bottom = (pl["y"] + (pl.get("lh") or 16) * len(texts) + 8) / grid_h
                out.append({"texts": texts, "top": top, "bottom": bottom})
        elif key.startswith("plate") and _strings(val):
            top = params.get("plate_top") if key == "plate" else None
            top = top / frame_h if isinstance(top, (int, float)) else None
            # one line of plate text with its padding is about 8% of the frame height
            out.append({"texts": _strings(val), "top": top, "bottom": None if top is None else top + 0.08})
        else:
            out += _plates(val, grid_h, frame_h)
    return out


def _pace_warnings(variant: dict, sb: dict, rules: dict, result: dict) -> list[str]:
    """Rules «The shot changes often, and so does the place» and «A story has a named hero» (CLAUDE.md):
    a shot held longer than max_shot_sec (a scene may say how many cuts it has inside: `cuts: 1`),
    fewer than min_places places (`place` of a scene) in a video of 30 s or longer, the hero's name not said."""
    out: list[str] = []
    scenes, wps = sb.get("scenes") or [], rules.get("words_per_sec") or 2.0
    longest = rules.get("max_shot_sec")
    for beat, sc in zip(variant["beats"], scenes):
        sec = len((beat.get("voice_text") or beat["text"]).split()) / wps
        shot = sec / (1 + int(sc.get("cuts") or 0))
        if longest and shot > longest:
            out.append(f"{beat['role']}: план держится ~{shot:.1f} с (больше {longest:g} с) — раздели на два плана: "
                       f"другой ракурс, крупность или место (или `cuts: N`, если смена кадра внутри сцены)")
    need = rules.get("min_places")
    if need and result["est_duration_sec"] >= 30:
        places = [str(sc["place"]).strip().lower() for sc in scenes if sc.get("place")]
        if len(places) < len(scenes):
            out.append(f"у {len(scenes) - len(places)} сцен из {len(scenes)} не указано место действия (`place: кабинет начальника`)")
        elif len(set(places)) < need:
            out.append(f"мест действия {len(set(places))} ({', '.join(sorted(set(places)))}), нужно хотя бы {need}: "
                       f"история идёт по миру героя (коридор, дом, улица), а не стоит в одной комнате")
    name = (sb.get("_lint") or {}).get("hero_name")
    if name:
        said = " ".join((b.get("voice_text") or "") + " " + b["text"] for b in variant["beats"]).lower()
        if str(name).lower()[:max(3, len(str(name)) - 2)] not in said:      # «Артём» → «Артёма», «Артёму»
            out.append(f"имя главного героя «{name}» ни разу не звучит в тексте серии")
    return out


def _look_warnings(variant: dict, sb: dict, result: dict) -> list[str]:
    """What the sceptic and the reviewer used to catch by eye (docs/roadmap.md, п. 2). Digits on a plate
    of a project that writes plate numbers as words are an ISSUE (appended to result["issues"]); the rest
    are warnings: they do not fail the lint, the storyboarder fixes them or says why not."""
    info = sb.get("_lint") or {}
    rules = {**library("rules"), **(variant.get("rules") or {})}
    band = rules.get("caption_band") or [0.66, 0.74]
    grid_h, frame_h = info.get("grid_h") or 1920, info.get("frame_h") or 1920
    warnings: list[str] = []
    for beat in variant["beats"]:
        role = beat["role"]
        for pl in _plates((beat.get("visual") or {}).get("params", {}), grid_h, frame_h):
            text = " ".join(pl["texts"])
            if info.get("numbers_on_plates") == "words" and re.search(r"\d", text):
                result["issues"].append(f"{role}: цифры на плашке «{text}» — в проекте числа на плашках пишутся словами "
                                        f"(look.numbers_on_plates: words)")
            elif info.get("pixel") and "9" in text:
                warnings.append(f"{role}: цифра 9 на плашке «{text}» — в пиксельном шрифте читается как «З»; напиши словом")
            if pl["top"] is not None and pl["top"] < band[1] and pl["bottom"] > band[0]:
                warnings.append(f"{role}: плашка «{text}» ({pl['top']:.0%}–{pl['bottom']:.0%} высоты кадра) заходит в полосу "
                                f"субтитров {band[0]:.0%}–{band[1]:.0%}")
        if info.get("language") in ("ru", "uk"):
            spoken = beat.get("voice_text") or beat["text"]
            latin = sorted(set(re.findall(r"[A-Za-z][A-Za-z'’-]*", spoken)))
            if latin:
                warnings.append(f"{role}: латиница в голосе ({', '.join(latin)}) — запиши в voice_text так, как это произносится")
    warnings += _pace_warnings(variant, sb, rules, result)
    limit = rules.get("draft_max_share", 0.93) * rules["max_duration_sec"]
    if result["est_duration_sec"] > limit and result["est_duration_sec"] <= rules["max_duration_sec"]:
        warnings.append(f"оценка длины {result['est_duration_sec']:.0f} с > {limit:.0f} с (93% потолка {rules['max_duration_sec']} с): "
                        f"платный голос длиннее черновика, финал может не влезть")
    return warnings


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
