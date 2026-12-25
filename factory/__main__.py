"""Command line: python -m factory <command> ...

  run    PRODUCT -n 10 [--writer template|claude-api|claude-cli] [--spend]
  plan   PRODUCT -n 10 [--writer ...]          scripts + cost estimate only, nothing rendered
  render RUN_DIR [--spend] [--only v01,v02]    render a planned run (re-runs skip finished variants)
  brief  PRODUCT [-o FILE]                     UGC creator brief
  doctor                                       what is configured, what is missing (prints no secrets)

Without --spend everything runs in $0 preview mode: silent voice track, placeholder avatar.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

from dotenv import load_dotenv

from . import __version__, brief, pipeline, project, storyboard
from .common import ROOT, ffmpeg_exe, load_config, load_product, read_json


def _print_plan(run_dir: Path) -> None:
    plan = read_json(run_dir / "plan.json")
    est = plan["estimate"]
    bad = [v["id"] for v in plan["variants"] if not v["lint"]["ok"]]
    print(f"plan: {run_dir}")
    print(f"  variants: {len(plan['variants'])}; lint issues: {', '.join(bad) or 'none'}")
    print(f"  paid render estimate: ${est['total_usd']} (~${est['per_creative_usd']} per creative, cap ${est['cap_usd']})")
    print(f"  review scripts: {run_dir / 'scripts.md'}")


def _print_results(run_dir: Path, results: dict) -> None:
    ok = sum(1 for r in results.values() if r.get("qa", {}).get("ok"))
    print(f"rendered: {ok}/{len(results)} passed QA → {run_dir / 'report.md'}, {run_dir / 'gallery.html'}")
    for vid, r in results.items():
        if "error" in r:
            print(f"  {vid}: ERROR {r['error']}")
        elif not r["qa"]["ok"]:
            print(f"  {vid}: QA " + "; ".join(f"{c['check']}={c['detail']}" for c in r["qa"]["checks"] if not c["ok"]))


def doctor() -> int:
    load_dotenv(ROOT / ".env", override=True)
    cfg = load_config()
    rows = [("ffmpeg", ffmpeg_exe()),
            ("ELEVENLABS_API_KEY", "set" if os.environ.get("ELEVENLABS_API_KEY") else "missing (needed for --spend)"),
            ("voice.voice_id", cfg["voice"]["voice_id"] or "missing (needed for --spend)"),
            ("HEYGEN_API_KEY", "set" if os.environ.get("HEYGEN_API_KEY") else "missing (needed for --spend)"),
            ("heygen.avatars", ", ".join(f"{k}={'set' if v else 'missing'}" for k, v in cfg["heygen"]["avatars"].items())),
            ("claude CLI", shutil.which("claude") or "not found (writer=claude-cli unavailable)"),
            ("ANTHROPIC_API_KEY", "set" if os.environ.get("ANTHROPIC_API_KEY") else "not set (or use `ant auth login`)")]
    for k, v in rows:
        print(f"  {k:<20} {v}")
    print("local ($0):")
    missing = 0
    for k, ok, hint in local_checks(cfg):
        missing += not ok
        print(f"  {'ok' if ok else '--'} {k:<28} {'' if ok else hint}")
    print("all local parts in place" if not missing else f"{missing} local part(s) missing: run /setup in Claude Code")
    return 0


def local_checks(cfg: dict) -> list[tuple[str, bool, str]]:
    """What the free local pipeline needs, as (name, present, how to get it). Used by doctor and /setup."""
    from .espeech_voice import VENV_PY
    from . import qwen_voice, sfx
    from .local_voice import models_dir
    m = models_dir()
    browsers = Path(os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or ROOT / "models" / "playwright")
    piper = cfg["voice"]["local"]["model"]
    hub = m / "hf" / "hub"
    return [
        ("models dir " + str(m), m.is_dir(), "create it or set VC_MODELS_DIR in .env"),
        ("Chromium (scenes)", any(browsers.glob("chromium*")), f"PLAYWRIGHT_BROWSERS_PATH={browsers} playwright install chromium"),
        (f"Piper {piper} (uk voice)", (m / "piper" / f"{piper}.onnx").exists(), "python -m piper.download_voices"),
        ("faster-whisper " + cfg["voice"]["whisper_model"], any((m / "whisper").glob(f"models--*whisper-{cfg['voice']['whisper_model']}")),
         "downloads on first local voice run, or /setup"),
        (".venv-tts (ru voice)", VENV_PY.exists(), "Python 3.12 + torch + f5-tts, ruaccent: /setup"),
        ("ESpeech model", (m / "espeech" / "espeech_tts_rlv2.pt").exists(), "/setup"),
        ("Vocos vocoder", (m / "vocos" / "pytorch_model.bin").exists(), "/setup"),
        ("Whisper large-v3-turbo (ru check)", (hub / "models--openai--whisper-large-v3-turbo").is_dir(), "downloads on first espeech run, or /setup"),
        ("RUAccent", (m / "ruaccent").is_dir(), "downloads on first espeech run, or /setup"),
        (".venv-sfx (earshot: scene sounds)", sfx.earshot_available(), "Python 3.12 + CPU torch + earshot[listen]: /setup"),
        ("earshot listening models (hear)", (m / "earshot" / "hf").is_dir(), "earshot doctor --fetch with EARSHOT_HOME: /setup"),
        ("ffprobe (hear a video or a track)", sfx.ffprobe_available(), f"ffprobe into {m / 'bin'}: /setup"),
        *[(f"Qwen3-TTS {h} (voices that act)", qwen_voice.available({"home": h}), "venv (torch cu128, qwen-tts), VoiceDesign, Base: docs/project_settings.md")
          for h in qwen_voice.homes()],
    ]


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:] if argv is None else argv
    if args[:1] == ["voices"]:                   # the library of free real voices (factory/voicelib.py)
        from . import voicelib
        return voicelib.main(args[1:])
    ap = argparse.ArgumentParser(prog="factory", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=f"video_conveyor {__version__}")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("run", "plan"):
        p = sub.add_parser(name)
        p.add_argument("product")
        p.add_argument("-n", type=int, default=1)
        p.add_argument("--writer", choices=["template", "claude-api", "claude-cli"])
        if name == "run":
            p.add_argument("--spend", action="store_true", help="call paid APIs (ElevenLabs, HeyGen)")
    p = sub.add_parser("render")
    p.add_argument("run_dir")
    p.add_argument("--spend", action="store_true")
    p.add_argument("--only", help="comma-separated variant ids")
    p = sub.add_parser("batch", help="render several storyboards at once (free local voice): voices on the GPU while the CPU draws")
    p.add_argument("storyboards", nargs="+", type=Path)
    p = sub.add_parser("make", help="render one video from a storyboard YAML")
    p.add_argument("storyboard")
    p.add_argument("--spend", action="store_true")
    p.add_argument("--reuse", help="RUN_DIR of a finished ElevenLabs run: keep its voice and pictures, redo only --redo scenes")
    p.add_argument("--redo", help="with --reuse: scene numbers (as on the sheet) to voice and draw again, e.g. 9 or 9,10")
    p.add_argument("--redo-picture", help="with --reuse: scene numbers whose PICTURE is drawn again; voice and timeline of the run stay as they are ($0, no ElevenLabs)")
    p.add_argument("--max-chars", type=int, default=250, help="with --reuse: stop before spending if the redone lines are longer")
    p.add_argument("--draft", action="store_true", help="voice with the project's voice.draft (free local voice), "
                   "not its final voice; project.yaml stays as it is ($0)")
    p = sub.add_parser("new-project", help="create projects/<slug>/ with project.yaml and a theme to tune")
    p.add_argument("slug")
    p.add_argument("--name")
    p.add_argument("--from-theme", default="default", help="base theme from library/themes")
    sub.add_parser("projects", help="list projects and examples")
    p = sub.add_parser("palette", help="hex colours of a palette or reference image")
    p.add_argument("image")
    p.add_argument("--max", type=int, default=24)
    p = sub.add_parser("still", help="render one frame of a scene in a project's style (style check)")
    p.add_argument("project")
    p.add_argument("template")
    p.add_argument("--params", default="{}", help="JSON params or @file.json")
    p.add_argument("--t", type=float, default=1.0, help="moment, seconds")
    p.add_argument("--dur", type=float, default=3.0, help="scene length the moment is in")
    p.add_argument("-o", "--out")
    p = sub.add_parser("copy-scene", help="copy a shared scene/include into a project to restyle it")
    p.add_argument("project")
    p.add_argument("name", help="template name (host_pixel) or include file (_world.js)")
    p = sub.add_parser("lint", help="check a storyboard without rendering (hook, numbers vs facts, phrases)")
    p.add_argument("storyboard")
    p = sub.add_parser("sheet", help="one still per storyboard scene in one image (storyboard review)")
    p.add_argument("storyboard")
    p.add_argument("--at", type=float, default=0.7, help="where in each scene, 0..1 (a scene's sheet_t wins)")
    p.add_argument("--scenes", help="only these scenes: 1,7,17 or 3-5 (after a fix look at what changed)")
    p.add_argument("-o", "--out")
    p = sub.add_parser("check", help="picture checks by code on every scene's live page: plates, black/frozen/jumping frames, edges")
    p.add_argument("storyboard")
    p.add_argument("--scenes", help="only these scenes: 1,7,17 or 3-5 (after a fix) → check_fix.md")
    p.add_argument("--t", choices=["mid", "all"], default="all",
                   help="all (default): the whole scene, frame by frame at a low resolution; mid: one still per scene (fast, no motion checks)")
    p.add_argument("--strict", action="store_true", help="exit 1 on an `important` finding too")
    p = sub.add_parser("assemble", help="merge EP/patches/*.yaml into the storyboard, rebuild scenes/PARAMS.md, make missing sounds, lint, check, sheet")
    p.add_argument("episode", help="the episode folder (or its storyboard.yaml)")
    p.add_argument("--t", choices=["mid", "all"], default="all", help="how `check` looks at the scenes")
    p = sub.add_parser("voice", help="voice every line with the free draft voice, no picture: fills the take cache for `make --draft`")
    p.add_argument("storyboard", nargs="+", help="several storyboards: all of them in one line to the card, the result goes into EP/voice/")
    p.add_argument("--keep", action="store_true", help="one storyboard: also write EP/voice/ (the sound, the time of every word)")
    p.add_argument("--draft", action="store_true", help="required: only the free local voice is pre-warmed, never a paid one")
    p = sub.add_parser("new-voice", help="voices for heroes out of descriptions (assets/voices/<name>.yaml): 3 samples each, the best one is chosen by measure")
    p.add_argument("yaml", nargs="+", type=Path)
    p.add_argument("--project", required=True, type=Path)
    p.add_argument("--out", type=Path, help="where all the samples go (default: PROJECT/assets/voices/_tries)")
    p.add_argument("--takes", type=int, default=3)
    p.add_argument("--pick", nargs="*", default=[], help="samples of an earlier run chosen by ear: ding_13.wav")
    p = sub.add_parser("frames", help="frames of a finished video per scene with its line (QA)")
    p.add_argument("run_dir")
    p.add_argument("--variant", default="v01")
    p.add_argument("--scenes", help="only these scenes: 1,7,17 or 3-5 (after a fix look at what changed)")
    p = sub.add_parser("viewer-pack", help="a finished video as a fresh viewer gets it (frames every 0.5 s, what is heard), "
                                          "nothing of the project: for the `viewer` agent")
    p.add_argument("run_dir")
    p.add_argument("--variant", default="v01")
    p.add_argument("--out", help="the pack folder (default RUN/viewer_pack)")
    p.add_argument("--step", type=float, default=0.5, help="seconds between frames")
    p = sub.add_parser("bible-check", help="storyboard vs the project's bible.md: scenes, voice, on-screen texts, tags")
    p.add_argument("storyboard")
    p.add_argument("--episode", type=int, required=True)
    p = sub.add_parser("promo-check", help="an episode's promo.md (captions, hashtags, cover) vs platform limits and facts")
    p.add_argument("promo")
    p.add_argument("storyboard")
    p = sub.add_parser("publish", help="publish a finished episode: checks → EP/publish_<platform>.json; --upload uploads it with the user's Chrome")
    p.add_argument("episode", help="the episode folder: projects/<slug>/episodes/<id> (with --login: or the project)")
    p.add_argument("--platform", default="youtube")
    p.add_argument("--again", action="store_true", help="publish an episode that published.json already has")
    p.add_argument("--login", action="store_true", help="open the project's Chrome profile of the platform to sign in once")
    p.add_argument("--at", metavar="'YYYY-MM-DD HH:MM'", help="scheduled: goes public at this local time (Studio's «Запланировать»)")
    p.add_argument("--upload", action="store_true", help="after the checks, upload the full final and record the link")
    p.add_argument("--done", metavar="URL", help="after the upload: write the link into published.json and log.md")
    p.add_argument("--visibility", choices=["public", "unlisted", "private"],
                   help="overrides publish.<platform>.visibility of project.yaml (with --done: what it was published as)")
    p = sub.add_parser("novel", help="a long book (ranobe): import a file / a saved site / chapter URLs, split into 1–3 min episodes")
    p.add_argument("action", choices=["import", "split", "episode", "status"])
    p.add_argument("project")
    p.add_argument("source", nargs="?", help="import: .txt/.md/.fb2/.epub/.html, a folder of saved pages, or a URL with {n}; episode: N")
    p.add_argument("--from", dest="first", type=int, default=1, help="import from a URL template: first chapter")
    p.add_argument("--to", dest="last", type=int, help="import from a URL template: last chapter")
    p.add_argument("--delay", type=float, default=1.5, help="seconds between two pages of a site")
    p.add_argument("--min", dest="lo", type=float, help="split: shortest episode, s (default novel.episode_sec or 60)")
    p.add_argument("--max", dest="hi", type=float, help="split: longest episode, s (default 180)")
    p.add_argument("--target", type=float, help="split: the length to aim at, s")
    p.add_argument("--mode", choices=["auto", "chapter"], help="split: auto (best cut in 1–3 min) or chapter (a chapter = an episode)")
    p = sub.add_parser("cast", help="the project's cast.yaml: name candidates, who is in a text, storyboard check, generated sprites")
    p.add_argument("action", choices=["scan", "who", "check", "sprites"])
    p.add_argument("target", help="project (scan, who, sprites) or EP/storyboard.yaml (check)")
    p.add_argument("--chapters", help="scan: a range like 1-50")
    p.add_argument("--min", dest="min_count", type=int, default=4, help="scan: least mentions of a name")
    p.add_argument("--chapter", type=int, help="who: chapter number (its text, and the outfits worn then)")
    p.add_argument("--text", help="who: a text file instead of a chapter")
    p.add_argument("--id", help="sprites: redraw only this character (the others are kept)")
    p.add_argument("--no-bake", action="store_true", help="sprites: PNG sheets only, no scenes/_cast.js")
    p = sub.add_parser("sprites", help="bake the project's PNG packs (sprites.yaml) into scenes/_sprites.js for the scenes to draw")
    p.add_argument("project")
    p = sub.add_parser("topics", help="story topics: top text posts that fit one video → PROJECT/topics.md (Stack Exchange without keys, Reddit with your own)")
    p.add_argument("project")
    p.add_argument("--source", choices=["stackexchange", "reddit"], help="default: series.topics.source of project.yaml, else stackexchange")
    p.add_argument("--sites", help="Stack Exchange sites, comma-separated: workplace, interpersonal, parenting, law, travel")
    p.add_argument("--subs", help="subreddits, comma-separated")
    p.add_argument("--period", help="hour | day | week | month | year | all (default: all for stackexchange, week for reddit)")
    p.add_argument("--top", type=int, default=10, help="how many topics to keep")
    p.add_argument("--limit", type=int, default=100, help="posts to read per site or subreddit")
    p.add_argument("--min-score", type=int)
    p.add_argument("--from-json", help="a saved Reddit listing instead of the network")
    p.add_argument("--login", action="store_true", help="open Chrome with the project's own Reddit profile to sign in once (no keys needed then)")
    p.add_argument("--mark", nargs=2, metavar=("ID", "STATUS"), help="record a judged story in PROJECT/stories.json: picked | rejected")
    p.add_argument("--note", default="", help="with --mark: why (rejected) or the series it became (picked)")
    p = sub.add_parser("sfx", help="a scene sound for a project: made by earshot (local) or found on Openverse → PROJECT/assets/sfx")
    p.add_argument("project")
    p.add_argument("sound", help="what it sounds like, in English: \"rockfall, big boulders\"")
    p.add_argument("--source", choices=["earshot", "openverse"], default="earshot")
    p.add_argument("--dur", type=float, help="earshot: seconds (for a looping bed)")
    p.add_argument("--search", action="store_true", help="openverse: only list what is found, download nothing")
    p.add_argument("--pick", type=int, default=1, help="openverse: which result to download (1 = the first)")
    p = sub.add_parser("sfx-credits", help="attribution lines of the project's Openverse sounds that need one (CC BY)")
    p.add_argument("project")
    p = sub.add_parser("hear", help="what a sound or video file sounds like, in words (earshot's listening models)")
    p.add_argument("file", help="a sound, a video, or a run folder (with --sounds)")
    p.add_argument("--what", help="a description to compare the file with")
    p.add_argument("--start", type=float, help="listen from this second")
    p.add_argument("--end", type=float, help="listen to this second")
    p.add_argument("--timeline", action="store_true", help="the whole track second by second: events, sections, loudness")
    p.add_argument("--sounds", action="store_true",
                   help="FILE is a run folder: every sound of the storyboard, heard in the video and matched with its words")
    p = sub.add_parser("voice-test", help="short PAID ElevenLabs takes with different settings, measured")
    p.add_argument("project")
    p.add_argument("--text", required=True)
    p.add_argument("--takes", required=True, help="JSON list of takes or @file.json: [{name, model_id, settings}]")
    p = sub.add_parser("approve", help="mark a project's style as approved")
    p.add_argument("project")
    p = sub.add_parser("brief")
    p.add_argument("product")
    p.add_argument("-o", "--out")
    sub.add_parser("doctor")
    a = ap.parse_args(argv)

    if a.cmd == "doctor":
        return doctor()
    if a.cmd == "brief":
        text = brief.creator_brief(load_product(a.product))
        if a.out:
            Path(a.out).write_text(text, encoding="utf-8")
            print(f"brief: {a.out}")
        else:
            print(text)
        return 0
    if a.cmd == "new-project":
        pdir = project.create(a.slug, a.name, a.from_theme)
        print(f"project: {pdir}")
        return 0
    if a.cmd == "projects":
        for pr in project.all_projects():
            th = project.load_yaml(Path(pr["_dir"]) / "theme.yaml") if (Path(pr["_dir"]) / "theme.yaml").exists() else {}
            tag = "example" if pr["_example"] else "project"
            print(f"  {pr.get('slug', '?'):<24} {tag:<8} style approved: {th.get('approved') or 'no':<12} {pr.get('name', '')}")
        return 0
    if a.cmd == "palette":
        print(" ".join(project.palette_from_image(a.image, a.max)))
        return 0
    if a.cmd == "copy-scene":
        print(f"copied: {project.copy_scene(project.find(a.project), a.name)}")
        return 0
    if a.cmd == "bible-check":
        from . import bible_check
        res = bible_check.check(a.storyboard, a.episode)
        print(f"scenes: {res['scenes']} (bible: {res['bible_scenes']})")
        for issue in res["issues"]:
            print(f"  ✗ {issue}")
        print("В кадре по библии (сверить по листу):")
        for f in res["frames"]:
            print(f"  {f}")
        print("bible-check: ok" if res["ok"] else "bible-check: FAILED")
        return 0 if res["ok"] else 1
    if a.cmd == "promo-check":
        from . import promo_check
        res = promo_check.check(a.promo, a.storyboard)
        print(f"platforms: {', '.join(res['platforms']) or '-'}")
        for issue in res["issues"]:
            print(f"  ✗ {issue}")
        print("promo-check: ok" if res["ok"] else "promo-check: FAILED")
        return 0 if res["ok"] else 1
    if a.cmd == "publish":
        from . import publish, tt_upload, yt_upload
        site = {"youtube": yt_upload, "tiktok": tt_upload}.get(a.platform)
        if a.login:
            if not site:
                print(f"  ✗ платформа {a.platform}: есть youtube, tiktok")
                return 1
            slug = publish.project_of(a.episode).name
            site.login(slug)
            print(f"Chrome opened with the profile of project {slug} ({site.profile(slug)}): sign in to the {a.platform} "
                  f"account of THIS project, then close every window of it")
            return 0
        if a.done:
            print(f"published: {publish.record(a.episode, a.platform, a.done, 'scheduled' if a.at else (a.visibility or 'public'), a.at or '')}")
            return 0
        try:
            res = publish.pack(a.episode, a.platform, a.again, a.visibility, a.at)
        except RuntimeError as e:
            print(f"  ✗ {e}")
            res = {"ok": False}
        for issue in res.get("issues", []):
            print(f"  ✗ {issue}")
        if res["ok"]:
            d = res["pack"]
            print(f"video: {d['video']} ({d['video_mb']} MB, {d['duration_sec']} s)")
            print(f"title: {d.get('title') or d.get('caption', '').splitlines()[0]}")
            print(f"visibility: {d['visibility']}{' at ' + d['publish_at'] if d['publish_at'] else ''}, made for kids: {d['made_for_kids']}, altered content: {d['altered_content']}")
            print(f"account: the {a.platform} login of project {d['project']} ({site.profile(d['project'])})")
            print(f"publish: ready → {res['out']}")
            if a.upload:
                try:
                    url = site.upload(res["pack"], Path(a.episode) / "publish_error.png")
                except yt_upload.NeedLogin as e:
                    print(f"  ✗ {e}")
                    return 2
                except Exception as e:        # noqa: BLE001 — the screenshot shows what the page was doing
                    print(f"  ✗ upload failed: {e}\n  screenshot: {Path(a.episode) / 'publish_error.png'}")
                    return 1
                print(f"published: {url} → {publish.record(a.episode, a.platform, url, d['visibility'], d['publish_at'])}")
        else:
            print("publish: NOT READY")
        return 0 if res["ok"] else 1
    if a.cmd == "novel":
        from . import novel
        pdir = project.find(a.project)
        if a.action == "import":
            source = a.source or (project.load(pdir).get("novel") or {}).get("source")
            if not source:
                ap.error("novel import needs SOURCE (or novel.source in project.yaml)")
            r = novel.import_book(pdir, source, a.first, a.last, a.delay)
            print(f"novel: {r['imported']} chapters read; the book has {r['chapters']} chapters ({r['first']}–{r['last']}), "
                  f"{r['words']} words → {novel.ndir(pdir)}")
            return 0
        if a.action == "split":
            r = novel.split(pdir, a.lo, a.hi, a.target, a.mode)
            print(f"novel: {r['episodes']} episodes ({r['kept']} made, kept as they are; {r['new']} planned), "
                  f"{r['min_sec']}–{r['max_sec']} s, ≈{r['hours']} h; shorter than min: {r['short']}, longer than max: {r['long']}")
            print(f"  → {novel.ndir(pdir) / 'episodes.json'}, table in {pdir / 'series.md'}")
            return 0
        if a.action == "episode":
            f = novel.episode_text(pdir, int(a.source))
            print(f"novel: {f}")
            return 0
        st = novel.status(pdir)
        print(json.dumps(st, ensure_ascii=False, indent=2, default=str))
        return 0
    if a.cmd == "cast":
        from . import cast
        if a.action == "check":
            issues = cast.check(Path(a.target))
            for i in issues:
                print(f"  ! {i}")
            print("cast: OK" if not issues else f"cast: {len(issues)} issue(s)")
            return 1 if issues else 0
        pdir = project.find(a.target)
        if a.action == "scan":
            first = last = None
            if a.chapters:
                lo, _, hi = a.chapters.partition("-")
                first, last = int(lo), int(hi or lo)
            print(f"cast: candidates → {cast.scan(pdir, first, last, a.min_count)}")
            return 0
        if a.action == "who":
            from . import novel
            if a.text:
                text = Path(a.text).read_text(encoding="utf-8")
            elif a.chapter:
                text = "\n\n".join(novel.chapter_paras(pdir, a.chapter)[1])
            else:
                ap.error("cast who needs --chapter N or --text FILE")
            print("\n".join(cast.who_md(cast.who(cast.load(pdir), text, a.chapter))))
            return 0
        r = cast.sprites(pdir, a.id, not a.no_bake)
        print(f"cast: {len(r['made'])} sheet(s) drawn for {r['characters']} generated character(s); approve {r['preview']}"
              + (f"; scenes draw them with castActor() from {r['js']}" if r["js"] else ""))
        return 0
    if a.cmd == "sprites":
        from . import sprites
        f = sprites.bake(project.find(a.project))
        print(f"sprites: {f} ({f.stat().st_size // 1024} KB)")
        return 0
    if a.cmd == "topics":
        from . import topics
        pdir = project.find(a.project)
        if a.mark:
            try:
                e = topics.mark(pdir, a.mark[0], a.mark[1], a.note)
            except ValueError as err:
                print(f"topics: {err}")
                return 1
            print(f"topics: {a.mark[0]} → {e['status']} ({e.get('title', '')}) → {pdir / 'stories.json'}")
            return 0
        if a.login:
            print(f"Reddit login of project {pdir.name}: sign in in the Chrome window and close it → {topics.login(pdir.name)}")
            return 0
        try:
            names = lambda s: [x.strip() for x in s.split(",") if x.strip()] if s else None   # noqa: E731
            out, found = topics.run(pdir, project.load(pdir), top=a.top, limit=a.limit, from_json=a.from_json, source=a.source,
                                    sites=names(a.sites), subreddits=names(a.subs), period=a.period, min_score=a.min_score)
        except RuntimeError as e:           # no keys: say what to do, no traceback
            print(f"topics: {e}")
            return 1
        for n, t in enumerate(found, 1):
            print(f"  {n:2}. ▲{t['score']:<6} {t['words']:>4} слов  {t['subreddit']}: {t['title'][:70]}")
        print(f"topics: {len(found)} → {out}")
        return 0
    if a.cmd == "voice-test":
        from . import voice_tune
        raw = Path(a.takes[1:]).read_text(encoding="utf-8-sig") if a.takes.startswith("@") else a.takes
        out = voice_tune.run(a.project, a.text, json.loads(raw))
        print(voice_tune.table(out))
        print(f"files: {out}")
        return 0
    if a.cmd == "sfx":
        from . import sfx
        pdir = project.find(a.project)
        if a.source == "openverse" and a.search:
            for i, item in enumerate(sfx.search_openverse(a.sound), 1):
                print(f"{i}. {item['title']} · {item['sec']} s · {item['license']} · {item['creator']} · {item['page']}")
            return 0
        f = sfx.fetch_openverse(pdir, a.sound, a.pick) if a.source == "openverse" else sfx.make_earshot(pdir, a.sound, a.dur)
        print(f"sfx: {f}")
        print(f"heard: {sfx.fit_line(f, a.sound)}")
        return 0
    if a.cmd == "sfx-credits":
        from . import sfx
        print("\n".join(sfx.credits(project.find(a.project))) or "no sound needs a credit")
        return 0
    if a.cmd == "hear":
        from . import sfx
        if a.sounds:
            run = Path(a.file)
            rows = sfx.audit(run / "v01" if (run / "v01").is_dir() else run)
            for r in rows:
                z = "  n/a" if r["z"] is None else f"{r['z']:+5.1f}"
                print(f"  scene {r['scene']:>2}  {r['window'][0]:6.2f}-{r['window'][1]:6.2f} s  z {z}  {r['verdict']:<14}  {r['sound']}")
            bad = [r for r in rows if r["verdict"] not in ("ok", "weak")]
            print(f"hear: {len(rows) - len(bad)}/{len(rows)} sounds are heard as what the storyboard names"
                  + ("" if not bad else "; replace the others (other words, parts, or Openverse)"))
            return 1 if bad else 0
        print(sfx.hear_track(Path(a.file)) if a.timeline else sfx.hear(Path(a.file), a.what, a.start, a.end))
        return 0
    if a.cmd == "approve":
        print(f"style approved: {project.approve(project.find(a.project))}")
        return 0
    if a.cmd == "lint":
        sb = storyboard.load(a.storyboard)
        res = storyboard.lint(storyboard.to_variant(sb), sb)
        pace = (sb.get("_lint") or {}).get("tempo_from_runs")
        how = f"{pace} words/s measured in this project's runs" if pace else "the rules' tempo; no rendered run of this project yet"
        print(f"scenes: {len(sb['scenes'])}, words: {res['words']} (~{res['est_duration_sec']:.0f}s of video at {how})")
        for warning in res.get("warnings", []):
            print(f"  ! {warning}")
        for issue in res["issues"]:
            print(f"  ✗ {issue}")
        from . import stage2
        ok = res["ok"]
        if any(stage2.is_ours(sc) for sc in sb["scenes"]):          # names, targets and word references of the engine
            ok = stage2.check(a.storyboard) == 0 and ok
        print("lint: ok" if ok else "lint: FAILED")
        return 0 if ok else 1
    if a.cmd == "sheet":
        from . import sheets
        for page in sheets.pages(sheets.storyboard_sheet(a.storyboard, Path(a.out) if a.out else None, a.at, sheets.scene_set(a.scenes))):
            print(f"sheet: {page}")
        return 0
    if a.cmd == "check":
        from . import check, sheets
        res = check.run(a.storyboard, sheets.scene_set(a.scenes), a.t)
        for f in res["findings"]:
            print(check.line(f))
        print(check.summary(res) + f" → {res['md']}")
        return 0 if res["ok"] and not (a.strict and res["count"]["important"]) else 1
    if a.cmd == "assemble":
        from . import assemble
        return assemble.main(a.episode, a.t)
    if a.cmd == "voice":
        if not a.draft:
            ap.error("voice pre-warms only the free draft voice: add --draft (a paid voice is bought by `make --spend`)")
        from . import prewarm
        try:
            if a.keep or len(a.storyboard) > 1:
                bad = 0
                for r in prewarm.run_many(a.storyboard):
                    print(prewarm.row(r), flush=True)
                    bad += bool(r.get("error"))
                return 1 if bad else 0
            res = prewarm.run(a.storyboard[0])
        except (ValueError, RuntimeError) as e:
            print(f"voice: {e}")
            return 1
        print(prewarm.report(res))
        return 0
    if a.cmd == "new-voice":
        from . import qwen_voice
        voice = (project.load(a.project).get("voice") or {}).get("draft") or {}
        put = a.project / "assets" / "voices"
        return qwen_voice.design(a.yaml, a.out or put / "_tries", put, voice, a.takes, a.pick)
    if a.cmd == "frames":
        from . import sheets
        for page in sheets.pages(sheets.run_frames(a.run_dir, a.variant, scenes=sheets.scene_set(a.scenes))):
            print(f"frames: {page}")
        return 0
    if a.cmd == "viewer-pack":
        from . import viewer
        out = viewer.pack(a.run_dir, a.out, a.variant, a.step)
        print(f"viewer-pack: {out} ({len(list(out.glob('frames_*.png')))} frame pages, heard.txt, video.mp4)")
        return 0
    if a.cmd == "still":
        import json as _json
        from .common import load_theme
        from .scenes import SceneRenderer
        pdir = project.find(a.project)
        params = _json.loads(Path(a.params[1:]).read_text(encoding="utf-8-sig") if a.params.startswith("@") else a.params)
        out = Path(a.out) if a.out else pdir / "assets" / f"still_{a.template}_{a.t:.1f}s.png"
        cfg = load_config()
        w, h, fps = cfg["video"]["width"], cfg["video"]["height"], cfg["video"]["fps"]
        theme = load_theme(str(pdir / "theme.yaml"))
        with SceneRenderer(w, h, fps, theme, project.scene_dirs(pdir)[:-1]) as r:
            png = r.still(a.template, params, a.t, a.dur)
        from .render import pixelate_image
        if (theme.get("style") or {}).get("pixel"):          # show the pixel look the video gets
            import io as _io
            from PIL import Image
            pixelate_image(Image.open(_io.BytesIO(png)), theme).save(out)
        else:
            out.write_bytes(png)
        print(f"still: {out}")
        return 0
    if a.cmd == "batch":
        from . import batch
        res = batch.run(a.storyboards)
        return 0 if all((x.get("qa") or {}).get("ok") for r in res.values() for x in r.values()) else 1
    if a.cmd == "make":
        if a.draft and (a.spend or a.reuse):
            ap.error("--draft is the free local voice: not with --spend or --reuse")
        try:
            run_dir = storyboard.plan(a.storyboard, draft=a.draft)
        except ValueError as e:
            ap.error(str(e))
        _print_plan(run_dir)
        kw = {}
        if a.reuse:
            from . import splice
            if bool(a.redo) == bool(a.redo_picture):
                ap.error("--reuse needs exactly one of --redo (new voice, --spend) or --redo-picture (picture only)")
            kw = {"reuse": Path(a.reuse), "redo": splice.parse_redo(a.redo or a.redo_picture, storyboard.load(a.storyboard)["scenes"]),
                  "max_chars": a.max_chars, "picture_only": bool(a.redo_picture)}
        results = pipeline.render_run(run_dir, spend=a.spend, **kw)
        _print_results(run_dir, results)
        return 0 if all(r.get("qa", {}).get("ok") for r in results.values()) else 1
    if a.cmd in ("plan", "run"):
        run_dir = pipeline.plan(a.product, a.n, a.writer)
        _print_plan(run_dir)
        if a.cmd == "plan":
            return 0
        spend = a.spend
    else:
        run_dir, spend = Path(a.run_dir), a.spend
    only = a.only.split(",") if getattr(a, "only", None) else None
    results = pipeline.render_run(run_dir, spend=spend, only=only)
    _print_results(run_dir, results)
    return 0 if all(r.get("qa", {}).get("ok") for r in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
