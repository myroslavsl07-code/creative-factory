"""Automatic checks on every finished creative. They grade the FILE on disk, not what the
pipeline believes it wrote: the video is opened and every frame decoded."""
from __future__ import annotations

import re
from pathlib import Path

import av


def probe(path: Path) -> dict:
    with av.open(str(path)) as c:
        v = c.streams.video[0]
        has_audio = bool(c.streams.audio)
        frames = sum(1 for _ in c.decode(video=0))
        duration = float(c.duration / av.time_base) if c.duration else 0.0
        return {"width": v.codec_context.width, "height": v.codec_context.height,
                "fps": float(v.average_rate or 0), "frames": frames,
                "duration": round(duration, 3), "audio": has_audio}


def motion_jitter(path: Path, only: list[list[int]] | None = None) -> dict:
    """Judder in moving shots, in grey levels.

    Frames are compared inside the product band (15–60% of height, away from captions and the
    hook title). A smooth move changes the picture by a steadily varying amount from frame to
    frame; a move that snaps to whole pixels alternates big and small changes. Score of a shot =
    mean |frame difference − its 7-frame moving average|. Cuts (a jump far above the typical
    change) split shots and are excluded; still shots (no change on most frames) are skipped.
    """
    import numpy as np
    diffs, prev = [], None
    with av.open(str(path)) as c:
        for f in c.decode(video=0):
            g = f.to_ndarray(format="gray", width=270, height=480).astype(np.float32)[72:288]
            if prev is not None:
                diffs.append(float(np.abs(g - prev).mean()))
            prev = g
    d = np.array(diffs)
    if not len(d):
        return {"worst": 0.0, "shots": []}
    med = float(np.median(d[d > 0])) if (d > 0).any() else 0.0
    cuts = np.where(d > max(8 * med, 6.0))[0]
    if only is not None:
        # Known shots: diff i compares frames i and i+1, so a shot [a, b) owns diffs a .. b-2.
        ranges = [(a, b - 1) for a, b in only]
    else:
        bounds = [0, *(cuts + 1).tolist(), len(d)]
        ranges = list(zip(bounds, bounds[1:]))
    shots = []
    for a, b in ranges:
        seg = np.delete(d[a:b], [c - a for c in cuts if a <= c < b])  # cut frames are not motion
        if len(seg) < 15 or (seg < 0.05).mean() > 0.3:
            continue
        trend = np.convolve(seg, np.ones(7) / 7, mode="same")
        shots.append({"frames": [int(a), int(b)], "jitter": round(float(np.abs(seg - trend)[3:-3].mean()), 3)})
    return {"worst": max((s["jitter"] for s in shots), default=0.0), "shots": shots}


def voice_loudness(variant: dict, timeline: dict, vdir: Path, rules: dict) -> dict | None:
    """Is the voice at a sane level, and is every line as loud as the others? Measured on the voice
    track line by line (the stretches the voice code leveled, else scene by scene). A line meant
    quieter (`voice_level: whisper`) is expected quieter by exactly that much."""
    from . import loudness, splice
    audio = vdir / str(timeline.get("audio") or "")
    if not audio.is_file() or "voice_level_db" not in rules:
        return None
    spans = timeline.get("voice_spans") or [
        {"start": b["start"], "end": b.get("speech_end", b["end"]), "speaker": src.get("speaker"), "level": src.get("voice_level")}
        for b, src in zip(timeline.get("beats") or [], variant.get("beats") or [])]
    lo, hi = rules["voice_level_db"]
    return loudness.check(splice.decode(audio), splice.SR, spans, lo, hi, rules["voice_level_spread_db"])


def sound_alike(a: str, b: str) -> bool:
    """Whisper wrote another word for the same sounds: a hum («м-м», «ммм», «тс-с») or an unstressed Russian vowel («выжал» / «выжил»,
    «эта» / «это»), «чж» of a Chinese name."""
    def said(w):
        w = re.sub(r"[\W_]+", "", w or "").lower()
        return re.sub(r"([^\Wаеёиоуыэюя])\1+", r"\1", w.replace("чж", "ч")).translate(str.maketrans("оэеяиыё", "аииииии"))
    x, y = said(a), said(b)
    vowels = set("аиую")
    if x == y:
        return bool(x)
    if x and y and not (set(x) | set(y)) & vowels:
        return True
    return len(x) == len(y) > 4 and sum(p != q for p, q in zip(x, y)) == 1 and all(p == q or {p, q} <= vowels for p, q in zip(x, y))


def captions_vs_voice(timeline: dict, heard: dict | None, script_text: str) -> list[tuple[str, str]] | None:
    """Words the captions show that the voice does not say (or the other way round), as Whisper heard the
    voice: line by line when the takes were heard one by one, else the whole track. None: nothing was heard."""
    from .translit import word_diff
    spans = [s for s in timeline.get("voice_spans") or [] if s.get("heard") is not None and s.get("text")]
    if spans:
        return [(a, b) for s in spans for a, b in word_diff(s["text"], s["heard"]) if not sound_alike(a, b)
                and not (re.search(r"\d-\w", s["heard"]) and a[:3] == b[:3] and b[-2:-1] == " ")]     # «пятая» heard as «5-е»
    if heard and heard.get("heard"):
        return word_diff(script_text, heard["heard"])
    return None


def voice_gaps(variant: dict, timeline: dict, rules: dict) -> dict | None:
    """Pauses between the lines: none longer than `max_line_gap_sec` (plus the scene's own `pause_after`),
    and two different speakers never back to back (`speaker_change_gap_sec`): it must be heard who speaks."""
    spans = timeline.get("voice_spans") or []
    if len(spans) < 2:
        return None
    long_gap, turn = float(rules.get("max_line_gap_sec", 1.2)), float(rules.get("speaker_change_gap_sec", 0.25))
    ends = [(b["end"], float(src.get("pause_after") or 0)) for b, src in zip(timeline.get("beats") or [], variant["beats"])]
    bad = []
    for n, (a, b) in enumerate(zip(spans, spans[1:]), start=1):
        gap = b["start"] - a["end"]
        # the beat this line belongs to = the first beat ending at or after the line; its `pause_after` silence may
        # be split between its own tail and the next beat's lead-in, so the beat end is not matched exactly
        pause = next((p for e, p in ends if e >= a["end"] - 0.25), 0.0)
        if gap > long_gap + pause:
            bad.append(f"{gap:.1f} s of no voice after line {n} ({a['end']:.1f} s)")
        if a.get("speaker") != b.get("speaker") and gap < turn:
            bad.append(f"lines {n}–{n + 1}: «{a.get('speaker') or 'narrator'}» and «{b.get('speaker') or 'narrator'}» "
                       f"only {max(gap, 0):.2f} s apart")
    return {"ok": not bad, "detail": "; ".join(bad[:6]) + (f" (+{len(bad) - 6})" if len(bad) > 6 else "")
            if bad else f"{len(spans) - 1} gaps within {long_gap:g} s, speaker turns ≥ {turn:g} s"}


def dead_air(video: Path, timeline: dict, rules: dict, stop: float | None) -> dict:
    """No silent stretch longer than `dead_air_sec` in the finished soundtrack (voice, sounds, music), except
    after a deliberate stop of the sound before the end (`music_stop`) and the hold after the last word."""
    import numpy as np
    from . import splice
    x = splice.decode(video)
    win = int(0.1 * splice.SR)
    n = len(x) // win
    if not n:
        return {"ok": True, "detail": "no audio"}
    rms = np.sqrt(np.mean(x[:n * win].reshape(n, win) ** 2, axis=1) + 1e-12)
    quiet = 20 * np.log10(rms) < -50.0
    words = timeline.get("words") or []
    last = (words[-1]["end"] + 0.3) if words else n * 0.1
    until = min(last, stop) if stop is not None else last
    limit = float(rules.get("dead_air_sec", 1.0))
    runs, start = [], None
    for i in range(n + 1):
        q = i < n and quiet[i] and i * 0.1 < until
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * 0.1 > limit and start * 0.1 > 0.2:
                runs.append((start * 0.1, i * 0.1))
            start = None
    if runs:
        return {"ok": False, "detail": "dead silence " + ", ".join(f"{a:.1f}–{b:.1f} s" for a, b in runs[:6])
                + " — add the place's distinct sounds (steps, a door, a lock) or the project's music bed"}
    return {"ok": True, "detail": f"no silence over {limit:g} s"}


def check(variant: dict, timeline: dict, result: dict, vdir: Path, cfg: dict, rules: dict) -> dict:
    checks = []

    def add(name: str, ok: bool, detail: str):
        checks.append({"check": name, "ok": bool(ok), "detail": detail})

    w, h, fps = cfg["video"]["width"], cfg["video"]["height"], cfg["video"]["fps"]
    info = probe(vdir / result["outputs"]["9x16"])
    add("resolution", (info["width"], info["height"]) == (w, h), f"{info['width']}x{info['height']}")
    add("fps", abs(info["fps"] - fps) < 0.5, f"{info['fps']:.2f}")
    add("decodes", info["frames"] >= int(result["duration"] * fps * 0.97),
        f"{info['frames']} frames decoded for {result['duration']:.2f}s")
    add("audio_track", info["audio"], "present" if info["audio"] else "missing")
    add("duration", rules["min_duration_sec"] <= info["duration"] <= rules["max_duration_sec"],
        f"{info['duration']:.1f}s (allowed {rules['min_duration_sec']}–{rules['max_duration_sec']})")
    add("hook_by_3s", result["hook_end"] <= rules["hook_max_sec"],
        f"hook ends at {result['hook_end']:.2f}s")
    speech = timeline["words"][-1]["end"] - timeline["words"][0]["start"] if timeline["words"] else 0
    wps = len(timeline["words"]) / speech if speech else 0
    add("speech_pace", wps <= rules["max_words_per_sec"], f"{wps:.2f} words/s")
    # Judder is judged on the zoom moves the factory generates; scene animations (typing, pops)
    # change irregularly by design and are deterministic by construction (factory/scenes.py).
    moves = [s["frames"] for s in result.get("shots", []) if s["kind"] in ("product_zoom", "endcard_zoom")]
    jit = motion_jitter(vdir / result["outputs"]["9x16"], moves if "shots" in result else None)
    add("motion_smooth", jit["worst"] <= rules["max_motion_jitter"], f"worst shot judder {jit['worst']:.3f}")
    add("script_lint", variant["lint"]["ok"], "; ".join(variant["lint"]["issues"]) or "clean")
    script_text = timeline.get("spoken_text") or " ".join(b.get("voice_text") or b["text"] for b in variant["beats"])
    if timeline.get("mode") == "local":
        from . import local_voice
        heard = local_voice.listen(vdir / timeline["audio"], timeline["spoken_text"], cfg)
        result["heard"] = heard
        add("voice_intelligible", heard["similarity"] >= rules["min_voice_similarity"],
            f"{heard['similarity']:.0%} of the script heard back by Whisper")
    if timeline.get("mode") == "elevenlabs":    # the paid voice is heard back too, in its language
        from . import local_voice
        lang = (variant.get("voice") or {}).get("language", "uk")
        heard = local_voice.listen(vdir / timeline["audio"], " ".join(b.get("voice_text") or b["text"] for b in variant["beats"]), cfg, lang)
        result["heard"] = heard
        add("voice_intelligible", heard["similarity"] >= rules["min_voice_similarity"],
            f"{heard['similarity']:.0%} of the script heard back by Whisper ({lang})")
    if timeline.get("mode") in ("espeech", "qwen"):     # every take was heard back by Whisper while voicing
        worst = min(timeline["matches"]) if timeline.get("matches") else 0
        add("voice_intelligible", worst >= rules["min_voice_similarity"],
            f"worst scene {worst:.0%} of the words heard back by Whisper")
    said = captions_vs_voice(timeline, result.get("heard"), script_text)
    if said is not None:
        # the preview voice (piper) is misheard by Whisper itself: its differences are listed, not failed
        add("captions_match_voice", not said or timeline.get("mode") == "local", "; ".join(f"caption «{a or '—'}» / voice «{b or '—'}»" for a, b in said[:6])
            + (f" (+{len(said) - 6})" if len(said) > 6 else "") if said else "every caption word is heard in the voice")
    loud = voice_loudness(variant, timeline, vdir, rules)
    if loud:
        result["voice_levels"] = loud["levels"]
        add("voice_loudness", loud["ok"], loud["detail"])
    audio = vdir / str(timeline.get("audio") or "")
    if audio.is_file() and "voice_noise_db" in rules:
        from . import loudness, splice
        noise = loudness.noise_check(splice.decode(audio), splice.SR, rules["voice_noise_db"])
        if noise:
            add("voice_noise", noise["ok"], noise["detail"])
    gaps = voice_gaps(variant, timeline, rules)
    if gaps:
        add("voice_gaps", gaps["ok"], gaps["detail"])
    if "dead_air_sec" in rules:
        air = dead_air(vdir / result["outputs"]["9x16"], timeline, rules, (result.get("sfx") or {}).get("music_stop"))
        add("dead_air", air["ok"], air["detail"])
    if result.get("sfx"):
        from . import sfx
        level = sfx.check(vdir, result["sfx"], rules)
        add("sfx_level", level["ok"], level["detail"])
    for name, file in result["outputs"].items():
        if name != "9x16":
            ok = (vdir / file).exists() and (vdir / file).stat().st_size > 0
            add(f"export_{name}", ok, file)
    return {"ok": all(c["ok"] for c in checks), "checks": checks, "probe": info}
