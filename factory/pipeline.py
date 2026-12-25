"""plan → render → QA → report. A run lives in runs/<date>_<product>/ and can be re-rendered:
variants that already have a passing final are skipped, so a crash or budget stop never pays twice."""
from __future__ import annotations

import datetime as dt
import shutil
import time
from pathlib import Path

from . import avatar, costs, espeech_voice, local_voice, matrix, qa, qwen_voice, render, report, script, splice, voice
from .common import RUNS, library, load_config, load_product, read_json, write_json


def plan(product_path: str, n: int, writer: str | None = None, run_dir: Path | None = None) -> Path:
    cfg = load_config()
    product = load_product(product_path)
    writer = writer or cfg["writer"]["default"]
    variants = matrix.build(product, n)
    meta = script.write(product, variants, writer, cfg["writer"]["model"])
    run_dir = run_dir or RUNS / f"{dt.datetime.now():%Y-%m-%d_%H%M%S}_{product['id']}"
    run_dir.mkdir(parents=True, exist_ok=True)
    est = costs.estimate(variants, cfg, writer)
    write_json(run_dir / "plan.json", {"product_path": str(Path(product_path).resolve()),
                                       "writer": meta, "variants": variants, "estimate": est})
    if meta.get("usage") and writer == "claude-api":
        costs.record(run_dir, "claude-api", "*", cfg["prices"]["claude_api_per_run"], str(meta["usage"]))
    (run_dir / "scripts.md").write_text(report.scripts_md(product, variants, est), encoding="utf-8")
    return run_dir


def free_mode(cfg: dict) -> str:
    """local = Piper voice if its model is on disk; preview = silent track (no models needed)."""
    return "local" if local_voice.available(cfg) else "preview"


def render_run(run_dir: Path, spend: bool = False, only: list[str] | None = None,
               reuse: Path | None = None, redo: list[int] | None = None,
               max_chars: int = splice.MAX_PAID_CHARS, picture_only: bool = False) -> dict:
    cfg = load_config()
    mode = "paid" if spend else free_mode(cfg)
    rules = library("rules")
    data = read_json(run_dir / "plan.json")
    product = load_product(data["product_path"]) if "product_path" in data else data["brief"]
    results = read_json(run_dir / "results.json", {})
    for v in data["variants"]:
        if only and v["id"] not in only:
            continue
        engine = (v.get("voice") or {}).get("engine")
        vmode = engine if not spend and engine in ("espeech", "qwen") else mode
        prev = results.get(v["id"])
        if prev and prev.get("qa", {}).get("ok") and prev.get("mode") == vmode:
            continue
        t0 = time.monotonic()
        vdir = run_dir / v["id"]
        vdir.mkdir(exist_ok=True)
        try:
            r = {**rules, **(v.get("rules") or {})}
            if reuse:
                results[v["id"]] = _render_redo(v, product, vdir, run_dir, cfg, r, vmode, Path(reuse), redo or [], max_chars, picture_only)
            else:
                results[v["id"]] = _render_variant(v, product, vdir, run_dir, cfg, r, vmode)
        except costs.BudgetStop as e:
            results[v["id"]] = {"error": str(e), "mode": vmode}
            write_json(run_dir / "results.json", results)
            raise
        except Exception as e:  # one broken variant must not sink the other nine
            results[v["id"]] = {"error": f"{type(e).__name__}: {e}", "mode": vmode}
        results[v["id"]]["seconds"] = round(time.monotonic() - t0, 1)
        tm = results[v["id"]].get("timings")
        if tm:      # where the time went, so a slow step is seen and not guessed
            print(f"  {v['id']}: {results[v['id']]['seconds']} s: voice {tm.get('voice', 0)}, scenes {tm.get('scenes', 0)} "
                  f"({tm.get('render_workers', 0)} browsers), encode {tm.get('encode', 0)}, checks {tm.get('qa', 0)}", flush=True)
        write_json(run_dir / "results.json", results)
    report.write(run_dir, product, data, results, costs.spent(run_dir))
    return results


def _render_variant(v, product, vdir, run_dir, cfg, rules, mode) -> dict:
    spend = mode == "paid"
    t0 = time.monotonic()
    est = read_json(run_dir / "plan.json")["estimate"]["per_variant"][v["id"]]
    if spend:
        costs.guard(run_dir, cfg, est["voice"], f"{v['id']} voice")
        timeline = voice.elevenlabs(v["beats"], vdir, cfg, v.get("voice"))
        cached = timeline.pop("cached", False)   # a take bought before for the same text: $0
        costs.record(run_dir, "elevenlabs", v["id"],
                     0.0 if cached else timeline["chars"] / 1000 * cfg["prices"]["elevenlabs_per_1k_chars"],
                     f"{timeline['chars']} chars" + (" (cached take, $0)" if cached else ""))
    elif mode == "espeech":
        timeline = espeech_voice.synthesize(v["beats"], vdir, v["voice"])
    elif mode == "qwen":
        timeline = qwen_voice.synthesize(v["beats"], vdir, v["voice"])
    elif mode == "local":
        timeline = local_voice.synthesize(v["beats"], vdir, cfg)
    else:
        timeline = voice.preview(v["beats"], vdir, rules["words_per_sec"])
    write_json(vdir / "timeline.json", timeline)
    t_voice = time.monotonic()

    segs = avatar.plan_segments(v, timeline)
    avatar_video = None
    if spend and segs:
        track = vdir / "avatar_track.wav"
        secs = avatar.build_track(vdir / timeline["audio"], segs, track)
        usd = secs * cfg["prices"]["heygen_per_sec"][cfg["heygen"]["engine"]]
        costs.guard(run_dir, cfg, usd, f"{v['id']} avatar")
        avatar_id = cfg["heygen"]["avatars"].get(v["avatar"], "")
        avatar_video = avatar.render(track, avatar_id, vdir / "avatar.mp4", cfg)
        costs.record(run_dir, "heygen", v["id"], usd, f"{secs:.1f}s {cfg['heygen']['engine']}")

    result = render.assemble(v, timeline, product, vdir, cfg, rules, avatar_video, segs)
    result["mode"] = mode
    t_qa = time.monotonic()
    result["qa"] = qa.check(v, timeline, result, vdir, cfg, rules)
    # where the time went, in seconds: voice, drawing the scenes, encoding and exports, the checks
    result["timings"] = {"voice": round(t_voice - t0, 1), **result.get("timings", {}), "qa": round(time.monotonic() - t_qa, 1)}
    if result["qa"]["ok"]:
        shutil.rmtree(vdir / "_work", ignore_errors=True)
    return result


def _frames(timeline: dict, fps: int, hold: float) -> list[int]:
    """Frame count of every scene's segment, exactly as render.assemble computes it."""
    n = len(timeline["beats"])
    out = []
    for i, t in enumerate(timeline["beats"]):
        dur = (round(t["end"] * fps) - round(t["start"] * fps)) / fps
        if i == n - 1:
            dur += round(hold * fps) / fps
        out.append(int(round(dur * fps)))
    return out


def _render_redo(v, product, vdir, run_dir, cfg, rules, mode, old_run: Path, redo: list[int], max_chars: int, picture_only: bool = False) -> dict:
    """The same video as `old_run` with only the scenes in `redo` voiced and drawn again."""
    fps = cfg["video"]["fps"]
    old_v = read_json(old_run / "plan.json")["variants"][0]
    old_dir = old_run / old_v["id"]
    old_tl, old_res = read_json(old_dir / "timeline.json"), read_json(old_run / "results.json")[old_v["id"]]
    problems = splice.reuse_problems(old_v["beats"], v["beats"], redo)
    segs = {i: old_dir / "_work" / f"seg_{i:02d}.mp4" for i in range(len(v["beats"])) if i not in redo}
    problems += [f"{p.name} of the old run is gone (it is deleted after a passed render)" for p in segs.values() if not p.exists()]
    if old_tl.get("mode") != "elevenlabs" or not redo:
        problems.append("--reuse needs an ElevenLabs run and at least one scene in --redo")
    if problems:
        raise RuntimeError("cannot reuse the run: " + "; ".join(problems))
    if picture_only:   # --redo-picture: the run's voice and timeline as they are, no paid call, only the picture
        for i in redo:
            for key in ("text", "voice_text"):
                if (old_v["beats"][i].get(key) or "") != (v["beats"][i].get(key) or ""):
                    raise RuntimeError(f"scene {i + 1}: «{key}» changed; --redo-picture keeps the voice, use --redo --spend")
        tl = dict(old_tl)
        shutil.copyfile(old_dir / old_tl["audio"], vdir / old_tl["audio"])
        tl["paid_chars"], tl["reused_from"] = 0, str(old_run)
        write_json(vdir / "timeline.json", tl)
        print(f"redo picture of scenes {[i + 1 for i in redo]}: voice and timeline reused, $0", flush=True)
    else:
        chars = sum(len(voice.spoken_of(v["beats"][i])) for i in redo)
        print(f"redo scenes {[i + 1 for i in redo]}: {chars} characters for the paid voice "
              f"(~${chars / 1000 * cfg['prices']['elevenlabs_per_1k_chars']:.3f}); limit {max_chars}", flush=True)
        if chars > max_chars:
            raise costs.BudgetStop(f"{chars} characters to voice > limit {max_chars}: nothing was spent")
        if mode != "paid":
            raise RuntimeError(f"nothing was spent: --redo needs --spend (new voice for {chars} characters)")
        costs.guard(run_dir, cfg, chars / 1000 * cfg["prices"]["elevenlabs_per_1k_chars"], "redo voice")

        audio, tl = splice.decode(old_dir / old_tl["audio"]), old_tl
        old_beats = list(old_v["beats"])
        paid = 0
        for i in redo:                                   # one paid call per scene, neighbours as context
            beat = v["beats"][i]
            prev_t = voice.spoken_of(v["beats"][i - 1]) if i > 0 else ""
            next_t = voice.spoken_of(v["beats"][i + 1]) if i + 1 < len(v["beats"]) else ""
            take = voice.elevenlabs_line(beat, prev_t, next_t, vdir, cfg, v.get("voice"), f"redo_{i + 1:02d}")
            usd = 0.0 if take["cached"] else take["chars"] / 1000 * cfg["prices"]["elevenlabs_per_1k_chars"]
            costs.record(run_dir, "elevenlabs", v["id"], usd,
                         f"scene {i + 1}: {take['chars']} chars" + (" (cached take, $0)" if take["cached"] else ""))
            paid += 0 if take["cached"] else take["chars"]
            inside = [w for w in tl["words"] if tl["beats"][i]["start"] <= w["start"] < tl["beats"][i]["end"]]
            from . import loudness            # the new take as loud as the rest of the video
            new_audio = loudness.leveled(loudness.cleaned(splice.decode(vdir / take["audio"]), splice.SR), splice.SR,
                                         (v.get("voice") or {}).get("level_db") or loudness.TARGET_DB,
                                         loudness.offset_of(beat.get("voice_level")))
            audio, shift = splice.splice_audio(audio, inside[0]["start"], inside[-1]["end"], new_audio,
                                               take["words"][0]["start"], take["words"][-1]["end"], fps)
            tl = splice.splice_timeline(tl, i, take["words"], take["words"][0]["start"], shift, fps,
                                        len(old_beats[i]["text"].strip()), len(beat["text"].strip()), "voice.wav",
                                        take.get("spoken"))
            old_beats[i] = beat
            print(f"scene {i + 1}: new voice {take['duration']:.2f}s, the video is {shift / fps:+.2f}s longer", flush=True)
        splice.write_wav(vdir / "voice.wav", audio)
        tl["mode"] = "elevenlabs"
        tl.pop("voice_spans", None)            # the splice moved the lines: QA measures scene by scene
        tl["chars"] = sum(len(voice.spoken_of(b)) for b in v["beats"])
        tl["paid_chars"], tl["reused_from"] = paid, str(old_run)
        write_json(vdir / "timeline.json", tl)


    hold = float(v.get("hold_sec", 0.0))
    now, was = _frames(tl, fps, hold), [s["frames"][1] - s["frames"][0] for s in old_res["shots"]]
    bad = [i + 1 for i in range(len(now)) if i not in redo and now[i] != was[i]]
    if bad:
        raise RuntimeError(f"scenes {bad} would change length: their old segments cannot be reused")
    reuse = {i: (p, old_res["shots"][i]["kind"]) for i, p in segs.items()}
    result = render.assemble(v, tl, product, vdir, cfg, rules, None, avatar.plan_segments(v, tl), reuse)
    result["mode"], result["reused_from"] = mode, str(old_run)
    result["qa"] = qa.check(v, tl, result, vdir, cfg, rules)
    if result["qa"]["ok"]:           # keep the segments: the next redo reuses them again
        for f in (vdir / "_work").iterdir():
            if not (f.name.startswith("seg_") and f.suffix == ".mp4"):
                shutil.rmtree(f, ignore_errors=True) if f.is_dir() else f.unlink()
    return result
