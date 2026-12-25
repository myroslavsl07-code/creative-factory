"""Offline tests: no network, no spend. The end-to-end test renders one real preview creative."""
from __future__ import annotations

import shutil

import pytest

from factory import avatar, costs, matrix, pipeline, render, script, voice
from factory.common import ROOT, fill, library, load_config, load_product, read_json

PRODUCT = ROOT / "products" / "neck-massager"


@pytest.fixture
def product():
    return load_product(PRODUCT)


def test_matrix_spreads_hook_mechanics(product):
    variants = matrix.build(product, 10)
    assert [v["id"] for v in variants] == [f"v{i:02d}" for i in range(1, 11)]
    assert len({v["hook_type"] for v in variants}) == 10, "10 variants should use 10 different hook mechanics"
    assert len({v["format"] for v in variants}) == len(library("formats"))


def test_every_hook_fits_three_seconds(product):
    rules = library("rules")
    for h in library("hooks"):
        text = fill(h["text"], product)
        assert script.count_words(text) <= rules["hook_max_words"], text


def test_template_scripts_pass_lint(product):
    variants = matrix.build(product, 10)
    script.write(product, variants, "template", "unused")
    bad = {v["id"]: v["lint"]["issues"] for v in variants if not v["lint"]["ok"]}
    assert not bad


def test_lint_catches_invented_numbers_and_medical_claims(product):
    v = {"beats": [{"text": "Шия болить?", "kind": "avatar"},
                   {"text": "Він лікує шию, і вже 98% покупців задоволені, як і 5000 людей.", "kind": "product"},
                   {"text": "Посилання під відео, замовляй.", "kind": "avatar"}]}
    issues = " ".join(script.lint(v, product)["issues"])
    assert "лікує" in issues
    assert "98" in issues and "5000" in issues


def test_unknown_placeholder_is_an_error_not_a_blank(product):
    with pytest.raises(KeyError):
        fill("{no_such_field}", product)


def test_timeline_cuts_cover_the_voice():
    beats = [{"text": "Перший біт тут.", "kind": "avatar"}, {"text": "Другий трохи довший біт.", "kind": "product"}]
    text, spans = voice._beat_spans(beats)
    starts, ends, dur = voice.estimated_timings(text, 2.6)
    tl = voice._timeline(text, spans, starts, ends, dur)
    assert tl["beats"][0]["start"] == 0.0 and tl["beats"][-1]["end"] == pytest.approx(dur, abs=1e-3)
    assert tl["beats"][0]["end"] == tl["beats"][1]["start"], "cuts must be contiguous"
    assert tl["beats"][0]["speech_end"] <= tl["beats"][0]["end"]
    assert [w["text"] for w in tl["words"]][:2] == ["Перший", "біт"]


def test_avatar_renders_only_presenter_beats():
    v = {"beats": [{"kind": "avatar"}, {"kind": "product"}, {"kind": "avatar"}]}
    tl = {"beats": [{"start": 0, "end": 2}, {"start": 2, "end": 5}, {"start": 5, "end": 6.5}]}
    segs = avatar.plan_segments(v, tl)
    assert [(s["beat"], s["offset"]) for s in segs] == [(0, 0.0), (2, 2.0)]
    assert sum(s["src_end"] - s["src_start"] for s in segs) == 3.5  # not the full 6.5 s


def test_caption_chunks_are_short_and_break_at_sentences():
    words = [{"text": t, "start": i, "end": i + 0.5} for i, t in enumerate("Шия болить. Це знайомо кожному офісному працівнику".split())]
    chunks = render.chunk_words(words)
    assert [" ".join(w["text"] for w in c) for c in chunks][0] == "Шия болить."
    assert all(len(c) <= 3 for c in chunks)


def test_caption_chunk_never_ends_on_a_hanging_preposition():
    words = [{"text": t, "start": i, "end": i + 0.5} for i, t in enumerate("Ночка проснулась в чужом лесу. И вдруг из дупла".split())]
    lines = [" ".join(w["text"] for w in c) for c in render.chunk_words(words)]
    assert not any(line.split()[-1] in ("в", "из") for line in lines), lines
    assert " ".join(lines) == "Ночка проснулась в чужом лесу. И вдруг из дупла"


def test_caption_chunk_never_splits_a_two_word_name():
    text = "Декабрь 1938-го: Отто Хан и Фриц Штрассман расщепили ядро урана."
    words = [{"text": t, "start": i, "end": i + 0.5} for i, t in enumerate(text.split())]
    lines = [" ".join(w["text"] for w in c) for c in render.chunk_words(words)]
    assert not any(line.endswith("Фриц") for line in lines), lines
    assert " ".join(lines) == text


def test_budget_guard_stops_before_overspend(tmp_path):
    cfg = load_config()
    cfg["budget"]["max_usd_per_run"] = 1.0
    costs.record(tmp_path, "heygen", "v01", 0.9, "test")
    costs.guard(tmp_path, cfg, 0.05, "fits")
    with pytest.raises(costs.BudgetStop):
        costs.guard(tmp_path, cfg, 0.2, "too much")


@pytest.mark.models
def test_preview_run_end_to_end(tmp_path, product):
    run_dir = pipeline.plan(str(PRODUCT), 1, "template", run_dir=tmp_path / "run")
    results = pipeline.render_run(run_dir)
    r = results["v01"]
    assert "error" not in r, r.get("error")
    assert r["qa"]["ok"], [c for c in r["qa"]["checks"] if not c["ok"]]
    assert set(r["outputs"]) == {"9x16"}, "only the vertical master by default; 1x1 and 4x5 are opt-in (config.yaml)"
    assert (run_dir / "report.md").exists() and (run_dir / "gallery.html").exists()
    assert read_json(run_dir / "costs.json", []) == [], "preview must not record any spend"
    shutil.rmtree(run_dir)


def test_llm_answer_is_parsed_and_beat_count_enforced(product):
    variants = matrix.build(product, 2)
    good = '{"variants": [' + ",".join(
        '{"id": "%s", "beats": [%s]}' % (v["id"], ",".join('"біт"' for _ in v["beats"])) for v in variants) + "]}"
    lines = script._parse_llm("Ось JSON:\n" + good, variants)
    assert len(lines["v01"]) == len(variants[0]["beats"])
    bad = good.replace('"біт",', "", 1)
    with pytest.raises(ValueError):
        script._parse_llm(bad, variants)


def test_captions_never_overlap():
    beats = [{"text": "POV: шия розслаблена за 15 хвилин.", "kind": "product"}]
    text, spans = voice._beat_spans(beats)
    starts, ends, dur = voice.estimated_timings(text, 2.6)
    tl = voice._timeline(text, spans, starts, ends, dur)
    ass = render.captions_ass(tl, beats[0]["text"], 2.0, 1080, 1920)
    def secs(ts):
        h, m, s = ts.split(":")
        return int(h) * 3600 + int(m) * 60 + float(s)
    caps = [line.split(",")[1:3] for line in ass.splitlines() if line.startswith("Dialogue: 0,")]
    spans_ = sorted((secs(a), secs(b)) for a, b in caps)
    assert all(spans_[i][1] <= spans_[i + 1][0] + 1e-6 for i in range(len(spans_) - 1))
    assert "хвилин." not in [l for l in ass.splitlines() if ",Hook," in l][0]


def test_speakable_turns_numbers_and_latin_into_cyrillic():
    from factory.local_voice import speakable
    assert speakable("1299") == "одна тисяча двісті дев'яносто дев'ять"
    assert speakable("4.8") == "чотири кома вісім"
    assert speakable("NeckRelax.") == "некрелакс."
    assert speakable("Шия") == "шия"
    assert speakable("превʼю") == "прев'ю"


def test_judder_check_fails_pixel_snapping_zoom_and_passes_ours(tmp_path, product):
    """The instrument is proven both ways: ffmpeg's zoompan (crop snapped to whole pixels, what
    the first version used) must be caught, our sub-pixel zoom must pass."""
    from factory import graphics, qa
    from factory.common import run_ffmpeg
    rules = library("rules")
    w, h, fps, frames = 1080, 1920, 30, 75
    still = graphics.product_still(None, product, tmp_path / "still.png", w, h)
    snapping = tmp_path / "snapping.mp4"
    run_ffmpeg(["-loop", "1", "-i", str(still), "-vf",
                f"zoompan=z='1+0.10*on/{frames}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s={w}x{h}:fps={fps}",
                "-frames:v", str(frames), *render.X264, str(snapping)])
    smooth = tmp_path / "smooth.mp4"
    render.segment_still_zoom(still, smooth, frames / fps, w, h, fps, zoom_in=True)
    bad, good = qa.motion_jitter(snapping)["worst"], qa.motion_jitter(smooth)["worst"]
    assert bad > rules["max_motion_jitter"], bad
    assert good <= rules["max_motion_jitter"], good


@pytest.mark.browser
def test_scene_frames_are_a_pure_function_of_time():
    """Rendering the same moment twice (in fresh pages) must give identical pixels: that is what
    makes scene motion judder-free and runs reproducible."""
    from factory.scenes import SceneRenderer
    params = {"prompt": "Зроби форму", "lines": ["def f():", "    return 1"], "badge": "ok", "file": "a.py"}
    with SceneRenderer(1080, 1920, 30) as r:
        a = r.still("code_ai", params, 1.7, 3.0)
        b = r.still("code_ai", params, 1.7, 3.0)
        c = r.still("code_ai", params, 0.3, 3.0)
    assert a == b
    assert a != c


def test_storyboard_lint_blocks_numbers_not_in_facts():
    from factory import storyboard
    sb = {"id": "x", "facts": ["7"], "scenes": [
        {"kind": "host", "text": "Досі пишеш код руками?"},
        {"kind": "screen", "text": "За 7 днів навчишся, як 500 студентів.",
         "visual": {"template": "versus", "params": {"title": "у 10 разів швидше",
                    "left": {"label": "a", "value": "b"}, "right": {"label": "c", "value": "d"}}}},
        {"kind": "host", "text": "Посилання в профілі, переходь."}]}
    issues = " ".join(storyboard.lint(storyboard.to_variant(sb), sb)["issues"])
    assert "500" in issues and "10" in issues and " 7 " not in issues


def test_storyboard_lint_blocks_zoom_and_crop():
    from factory import storyboard
    sb = {"id": "x", "scenes": [
        {"kind": "screen", "text": "Раз.", "visual": {"template": "graveyard", "params": {"zoom": 3, "cx": 90}}},
        {"kind": "screen", "text": "Два.", "visual": {"template": "graveyard", "params": {"fx": {"crop": [0, 0, 50, 50]}}}},
        {"kind": "screen", "text": "Три.", "visual": {"template": "graveyard", "params": {"zoom": 1}}}]}
    issues = storyboard.lint(storyboard.to_variant(sb), sb)["issues"]
    crops = [i for i in issues if "кроп/зум" in i]
    assert len(crops) == 2 and "zoom: 3" in crops[0] and "crop" in crops[1]


@pytest.mark.models
@pytest.mark.browser
def test_storyboard_end_to_end(tmp_path):
    from factory import storyboard
    run_dir = storyboard.plan(ROOT / "examples" / "ai-dev-course" / "storyboards" / "ai-dev-course.yaml")
    assert run_dir.parent == ROOT / "examples" / "ai-dev-course" / "runs", "a project renders into its own runs/"
    try:
        r = pipeline.render_run(run_dir)["v01"]
        assert "error" not in r, r.get("error")
        assert r["qa"]["ok"], [c for c in r["qa"]["checks"] if not c["ok"]]
        assert 13.0 <= r["duration"] <= 17.0
        assert [s["kind"] for s in r["shots"]] == ["host_pixel", "screen", "screen", "host_pixel", "screen"]
        from factory import sheets
        frames = sheets.run_frames(run_dir)                 # what the QA agent looks at
        assert frames.exists() and frames.stat().st_size > 50_000
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


def test_theme_scene_roles_cover_what_the_world_uses():
    """Every colour role the rainy world and the presenter read must exist in the theme; a missing
    role renders as transparent and silently punches a hole in the frame."""
    import re
    from factory.common import load_theme
    from factory.scenes import SCENES
    used = set()
    for f in ("_world.js", "_world_object.js", "host_pixel.html"):
        used |= set(re.findall(r"\bC\.([a-z_]+)", (SCENES / f).read_text(encoding="utf-8")))
    for name in ("rain-pixel", "rain-earth", str(ROOT / "examples" / "ai-dev-course" / "theme.yaml")):
        missing = used - set(load_theme(name)["scene"])
        assert not missing, (name, missing)


def test_every_theme_survives_the_trip_into_a_scene():
    """A YAML value that JSON cannot hold (an unquoted date, say) must not break scene rendering:
    that exact bug shipped once in the rain-pixel theme."""
    from factory.common import LIBRARY, load_theme
    from factory.scenes import build_html
    for f in (LIBRARY / "themes").glob("*.yaml"):
        theme = load_theme(f.stem)
        theme["probe"] = __import__("datetime").date(2026, 12, 11)
        assert "window.THEME" in build_html("title", {"lines": ["x"]}, 1.0, theme)


def test_new_project_gets_full_skeleton_and_unapproved_style(tmp_path):
    from factory import project
    from factory.common import load_yaml
    pdir = project.create("Мій Проєкт 2", base_theme="rain-pixel", root=tmp_path)
    assert pdir.name == "mii-proiekt-2", "Cyrillic titles are transliterated, not dropped"
    assert (pdir / "project.yaml").exists()
    assert all((pdir / d).is_dir() for d in project.SUBDIRS)
    assert load_yaml(pdir / "theme.yaml")["approved"] is False, "a new project's style starts unapproved"
    assert project.for_path(pdir / "storyboards" / "x.yaml") == pdir.resolve()
    with pytest.raises(FileExistsError):
        project.create(pdir.name, root=tmp_path)


def test_project_scene_overrides_the_shared_one(tmp_path):
    from factory import project
    from factory.scenes import build_html
    pdir = project.create("override", root=tmp_path)
    (pdir / "scenes" / "title.html").write_text("<!--BASE--><p>PROJECT TITLE</p><script>window.renderAt=()=>{}</script>",
                                                encoding="utf-8")
    html = build_html("title", {"lines": ["x"]}, 1.0, {}, project.scene_dirs(pdir)[:-1])
    assert "PROJECT TITLE" in html
    assert "PROJECT TITLE" not in build_html("title", {"lines": ["x"]}, 1.0, {})


@pytest.mark.browser
def test_new_prod_toolchain_end_to_end(tmp_path):
    """The steps /new_prod drives, in order: project → palette from an image → own copy of a scene
    → a style still in the project's theme → approval."""
    from factory import project
    from factory.common import load_theme, load_yaml
    from factory.scenes import SceneRenderer
    pal = project.palette_from_image(ROOT / "examples" / "ai-dev-course" / "assets" / "palette.png")
    assert len(pal) == 20 and set(pal) == set(load_theme("rain-pixel")["palette"]), "swatches come back exactly"
    pdir = project.create("toolchain", base_theme="rain-pixel", root=tmp_path)
    copied = project.copy_scene(pdir, "host_pixel")
    copied.write_text(copied.read_text(encoding="utf-8").replace("C.scarf_light", "C.eye_high"), encoding="utf-8")
    with SceneRenderer(1080, 1920, 30, load_theme(str(pdir / "theme.yaml")), project.scene_dirs(pdir)[:-1]) as r:
        png = r.still("host_pixel", {"loud": [0.9]}, 1.0, 3.0)
    assert png[:8] == b"\x89PNG\r\n\x1a\n"
    assert load_yaml(pdir / "theme.yaml")["approved"] is False
    day = project.approve(pdir)
    assert load_yaml(pdir / "theme.yaml")["approved"] == day
    assert project.approve(pdir) == day and (pdir / "theme.yaml").read_text(encoding="utf-8").count("approved:") == 1


@pytest.mark.browser
def test_storyboard_sheet_and_cli_lint(tmp_path):
    from factory import sheets
    from factory.__main__ import main
    sb = ROOT / "examples" / "ai-dev-course" / "storyboards" / "ai-dev-course.yaml"
    assert main(["lint", str(sb)]) == 0
    out = sheets.storyboard_sheet(sb, tmp_path / "sheet.png")
    from PIL import Image
    assert Image.open(out).size[0] > 1000, "five scenes tiled four per row"


def test_agents_are_cheap_and_the_sceptic_only_reads():
    import yaml
    agents = {}
    for f in (ROOT / ".claude" / "agents").glob("*.md"):
        head = f.read_text(encoding="utf-8").split("---")[1]
        agents[f.stem] = yaml.safe_load(head)
    assert set(agents) >= {"planner", "storyboarder", "sceptic", "reviewer", "dev", "qa"}
    # the fresh viewer (.claude/agents/viewer.md) is the one deliberate exception: the user put it on its own model
    assert all(a["model"] in ("sonnet", "haiku") for n, a in agents.items() if n != "viewer"), "agents run cheaper than the main chat"
    for read_only in ("sceptic", "reviewer"):
        assert not {"Write", "Edit", "Bash"} & {t.strip() for t in agents[read_only]["tools"].split(",")}
    video = (ROOT / ".claude" / "commands" / "video.md").read_text(encoding="utf-8")
    assert all(f"`{name}`" in video for name in agents), "the orchestrator knows every agent"


def test_new_project_name_with_colon_and_a_bom_theme(tmp_path):
    """A name like «Тест: космос» must stay valid YAML, and a theme saved with a BOM is approved in place."""
    from factory import project
    from factory.common import load_yaml
    pdir = project.create("test-colon", name='Тест: "Космос" # за минуту', base_theme="rain-pixel", root=tmp_path)
    data = load_yaml(pdir / "project.yaml")
    assert data["name"] == 'Тест: "Космос" # за минуту'
    assert data["promo"]["cover_pattern"] == 'Тест: "Космос" # за минуту · {title}'
    theme = pdir / "theme.yaml"
    theme.write_bytes(b"\xef\xbb\xbf" + theme.read_bytes())            # what PowerShell's `Set-Content -Encoding utf8` writes
    day = project.approve(pdir)
    assert theme.read_text(encoding="utf-8").count("approved:") == 1 and load_yaml(theme)["approved"] == day


def _lint_sb(scenes, **info):
    from factory import storyboard
    sb = {"id": "x", "facts": ["243", "1946"], "scenes": scenes,
          "_lint": {"language": "ru", "pixel": True, "grid_h": 384, "frame_h": 1920, **info}}
    return storyboard.lint(storyboard.to_variant(sb), sb)


def _scene(text, params=None, **extra):
    return {"kind": "screen", "text": text, "visual": {"template": "title", "params": params or {}}, **extra}


def test_lint_plates_digits_caption_band_and_latin_voice():
    hook, tail = _scene("Короткий хук про космос."), _scene("И ещё немного слов, чтобы ролик был не короче двенадцати секунд, вот так, да, да, да, ещё, ещё, и ещё несколько слов про запас.", cuts=2)
    # digits on a plate: an issue only when the project writes plate numbers as words
    digits = _scene("Оборот длится очень долго.", {"plates": [{"lines": ["ОБОРОТ · 243"], "y": 30}]})
    res = _lint_sb([hook, digits, tail], numbers_on_plates="words")
    assert not res["ok"] and any("цифры на плашке" in i and "scene2" in i for i in res["issues"])
    assert _lint_sb([hook, digits, tail])["ok"], "without the project setting a fact on a plate is fine"
    # a counter named in the project keeps its digits, and nothing else does
    rule = {"numbers_on_plates": "words", "plate_numbers_allowed": r"ДЕНЬ \d{1,3}"}
    plate = lambda text, **info: any("цифры на плашке" in i for i in _lint_sb([hook, _scene("Месяц.", {"plates": [{"lines": [text], "y": 30}]}), tail], **info)["issues"])
    assert plate("ДЕНЬ 18", numbers_on_plates="words") and not plate("ДЕНЬ 18", **rule)
    assert plate("ОБОРОТ · 243", **rule) and plate("ДЕНЬ 18 ИЗ 100", **rule)
    # a 9 in a pixel font reads as «З»: a warning, not a failure
    nine = _scene("Это было давно.", {"plates": [{"lines": ["УЛАМ · 1946"], "y": 30}]})
    res = _lint_sb([hook, nine, tail])
    assert res["ok"] and any("цифра 9" in w for w in res["warnings"])
    # caption band 66–74%: y 232 on a 384 grid ends at 256 = 67%, inside; y 50 (13%) is far above, in the safe zone
    low = _scene("Плашка внизу.", {"plates": [{"lines": ["НИЗКО"], "y": 232}, {"lines": ["ВЫСОКО"], "y": 50}]})
    warns = _lint_sb([hook, low, tail])["warnings"]
    assert any("НИЗКО" in w and "полосу" in w for w in warns) and not any("ВЫСОКО" in w for w in warns)
    px = _scene("Плашка в пикселях кадра.", {"plate": "НИЗ", "plate_top": 1300})
    assert any("НИЗ" in w and "полосу" in w for w in _lint_sb([hook, px, tail])["warnings"])
    assert not _lint_sb([hook, _scene("Плашка сверху.", {"plate": "ВЕРХ", "plate_top": 230}), tail])["warnings"]
    # Latin in what the voice reads: flagged until voice_text spells it out
    res = _lint_sb([hook, _scene("Агентство ARPA дало деньги."), tail])
    assert res["ok"] and any("ARPA" in w and "scene2" in w for w in res["warnings"])
    assert not _lint_sb([hook, _scene("Агентство ARPA дало деньги.", voice_text="Агентство АРПА дало деньги."), tail])["warnings"]
    assert not _lint_sb([hook, _scene("Агентство ARPA дало деньги."), tail], language="en")["warnings"]


def test_project_tempo_is_the_median_pace_of_its_latest_runs(tmp_path):
    from factory import project
    from factory.common import write_json
    assert project.tempo(tmp_path) is None, "no runs yet"
    for name, pace in [("2026-12-01_100000_a", 2.0), ("2026-12-02_100000_b", 2.5), ("2026-12-03_100000_c", 2.7)]:
        write_json(tmp_path / "runs" / name / "results.json",
                   {"v01": {"qa": {"checks": [{"check": "speech_pace", "ok": True, "detail": f"{pace:.2f} words/s"}]}}})
    (tmp_path / "runs" / "2026-12-04_100000_broken").mkdir()            # a run that never finished
    assert project.tempo(tmp_path) == 2.5
    assert project.tempo(tmp_path, last=1) == 2.7, "the newest run first"


def test_a_spelled_acronym_heard_in_latin_is_not_a_misheard_take():
    from factory.translit import word_score
    assert word_score("Пьяный начальник уволил меня за кей-эф-си.", "Пьяный начальник уволил меня за KFC.") == 1.0
    assert word_score("кей-эф-си — это чистое зло!", "KFC — это чистое зло.") == 1.0
    assert word_score("кей-эф-си — это чистое зло!", "Кей, все зло.") < 0.6, "a swallowed line still fails"
    assert word_score("Реактор ИТЭР строят во Франции.", "Реактор ITER строят во Франции.") >= 0.8, "an acronym read as a word is scored as before"


def test_render_workers_come_from_the_cpu_share_or_a_fixed_number(monkeypatch):
    from factory import scenes
    monkeypatch.delenv("VC_RENDER_WORKERS", raising=False)
    monkeypatch.setattr(scenes.os, "cpu_count", lambda: 16)
    assert scenes.render_workers({}) == 8 and scenes.render_workers({"video": {"cpu_share": 0.75}}) == 12
    assert scenes.render_workers({"video": {"render_workers": 3}}) == 3
    monkeypatch.setattr(scenes.os, "cpu_count", lambda: 1)
    assert scenes.render_workers({}) == 1
    monkeypatch.setenv("VC_RENDER_WORKERS", "5")
    assert scenes.render_workers({"video": {"render_workers": 3}}) == 5


@pytest.mark.browser
def test_scenes_drawn_in_parallel_chunks_are_the_same_video(tmp_path):
    """A scene cut into chunks and drawn by several browsers has the same frames as one drawn in one go."""
    from factory import qa, scenes
    jobs = lambda d: [{"template": "code_ai", "params": {"prompt": "Зроби форму", "lines": ["def f():", "    return 1"], "badge": "ok", "file": "a.py"}, "out": d / f"s{k}.mp4", "dur": dur} for k, dur in enumerate((1.5, 0.5))]   # noqa: E731
    one, many = tmp_path / "one", tmp_path / "many"
    one.mkdir(), many.mkdir()
    scenes.render_many(jobs(one), 270, 480, 30, workers=1)
    scenes.render_many(jobs(many), 270, 480, 30, workers=3, chunk_sec=0.5)
    assert sorted(p.name for p in many.iterdir()) == ["s0.mp4", "s1.mp4"], "chunk files are joined and removed"
    for k, frames in enumerate((45, 15)):
        a, b = qa.probe(one / f"s{k}.mp4"), qa.probe(many / f"s{k}.mp4")
        assert a["frames"] == b["frames"] == frames
    from PIL import Image, ImageChops
    import subprocess
    from factory.common import ffmpeg_exe
    for d in (one, many):          # the frame just after a chunk border (frame 16 of 45)
        subprocess.run([ffmpeg_exe(), "-loglevel", "error", "-y", "-i", str(d / "s0.mp4"), "-vf", "select=eq(n\\,16)", "-frames:v", "1", str(d / "f.png")], check=True)
    diff = ImageChops.difference(Image.open(one / "f.png").convert("L"), Image.open(many / "f.png").convert("L"))
    d = sorted(diff.getdata())          # a keyframe at the chunk border is coded a little differently: judge the bulk, not one pixel
    assert sum(d) / len(d) <= 3 and d[int(len(d) * 0.995)] <= 24, "only encoder noise may differ"


def test_a_word_written_together_or_apart_is_not_a_misheard_take():
    from factory.translit import word_score
    assert word_score("Новый менеджер зовёт меня на встречу.", "Новый менеджер зовет меня навстречу.") == 1.0
    assert word_score("Увольнение спьяну, без бумаг, никто исполнять не станет.", "Увольнение с пьяну без бумаг никто исполнять не станет.") == 1.0
    assert word_score("Утром я всё же пришёл.", "В утром я все же пришел.") < 1.0, "an extra word still counts"
    assert word_score("Про увольнение — ни следа.", "Про увольнение не следа.") < 1.0, "a wrong word still counts"
    assert word_score("Он пришёл на встречу.", "Он пришёл.") == 0.5


def test_lint_warns_on_a_long_shot_few_places_and_a_hero_never_named():
    from factory import storyboard
    line = "Начальник вызвал его к себе и долго молчал, глядя в окно на парковку внизу."      # 14 words, ~7 s
    sb = {"id": "t", "title": "t", "goal": "g", "facts": [], "_lint": {"hero_name": "Артём"},
          "_rules": {"max_duration_sec": 110, "words_per_sec": 2.0},
          "scenes": [{"kind": "host", "text": line, "place": "кабинет"} for _ in range(5)]}
    warn = storyboard.lint(storyboard.to_variant(sb), sb)["warnings"]
    assert sum("план держится" in w for w in warn) == 5
    assert any("мест действия 1" in w for w in warn)
    assert any("Артём" in w for w in warn)
    for sc, place in zip(sb["scenes"], ["кабинет", "коридор", "дом", "кабинет", "улица"]):
        sc.update(place=place, cuts=1, text="Артёму " + line)
    assert storyboard.lint(storyboard.to_variant(sb), sb)["warnings"] == []
    del sb["scenes"][2]["place"]
    assert any("не указано место" in w for w in storyboard.lint(storyboard.to_variant(sb), sb)["warnings"])


def test_a_long_sheet_is_cut_into_readable_pages(tmp_path):
    from PIL import Image
    from factory import sheets
    tiles = [(Image.new("RGB", (108, 192), (40, 40, 60)), f"scene {i + 1}", "line") for i in range(26)]
    first = sheets._grid(tiles, 4, tmp_path / "sheet.png")
    got = sheets.pages(first)
    assert [p.name for p in got] == ["sheet.png", "sheet_2.png", "sheet_3.png"], "12 tiles a page"
    assert all(Image.open(p).size[1] <= 1800 for p in got)
    sheets._grid(tiles[:5], 4, tmp_path / "sheet.png")
    assert sheets.pages(first) == [first], "pages of the longer sheet are removed"
    assert sheets.scene_set("1,7,17") == {1, 7, 17} and sheets.scene_set("3-5,9") == {3, 4, 5, 9} and sheets.scene_set(None) is None


def test_a_sheet_of_some_scenes_does_not_replace_the_full_sheet(tmp_path):
    from factory import sheets
    sb = tmp_path / "storyboard.yaml"
    assert sheets.sheet_path(sb).name == "storyboard_sheet.png"
    assert sheets.sheet_path(sb, {2, 7}).name == "storyboard_sheet_fix.png"
    assert sheets.pages(sheets.sheet_path(sb)) == [sheets.sheet_path(sb)], "the fix sheet is not a page of the full one"


def test_safe_zone_captions_plates_and_bright_hook():
    hook, tail = _scene("Короткий хук про космос."), _scene("И ещё немного слов, чтобы ролик был не короче двенадцати секунд, вот так, да, да, да, ещё, ещё, и ещё несколько слов про запас.", cuts=2)
    top = _scene("Плашка под статус-баром.", {"plate": "ВЕРХ", "plate_top": 60})
    assert any("ВЕРХ" in w and "безопасной зоны" in w for w in _lint_sb([hook, top, tail])["warnings"])
    from factory import storyboard
    res = {"issues": []}
    v = {"beats": [], "hook_title": True}
    sb = {"_lint": {"hook_box": "#ffe500"}}
    warns = storyboard._safe_zone(v, sb, {"caption_band": [0.84, 0.92]}, res, 1920, 1920)
    assert any("вне безопасной зоны" in i for i in res["issues"]), "captions under the platform's bottom bar"
    assert any("хук-плашка яркая" in w for w in warns)
    res = {"issues": []}
    assert not storyboard._safe_zone(v, {"_lint": {"hook_box": "#07060f"}}, {}, res, 1920, 1920) and not res["issues"]


def test_text_and_voice_text_must_say_the_same_words():
    hook, tail = _scene("Короткий хук про космос."), _scene("И ещё немного слов, чтобы ролик был не короче двенадцати секунд, вот так, да, да, да, ещё, ещё, и ещё несколько слов про запас.", cuts=2)
    bad = _lint_sb([hook, _scene("Сегодня здесь только я.", voice_text="Сегодня здесь ночую я."), tail])
    assert not bad["ok"] and any("говорят разное" in i for i in bad["issues"])
    ok = _lint_sb([hook, _scene("Агентство ARPA дало деньги.", voice_text="Агентство АРПА дало деньги."), tail])
    assert ok["ok"]


def test_word_diff_and_captions_vs_voice():
    from factory.translit import word_diff
    from factory import qa
    assert word_diff("Мы столько суток не спали.", "Вы столько суток не спали") == [("мы", "вы")]
    assert word_diff("В 12 часов", "в двенадцать часов") == []
    tl = {"voice_spans": [{"start": 0, "end": 1, "text": "Нам комнату.", "heard": "Нам комнату"},
                          {"start": 1.4, "end": 2, "text": "Сегодня здесь только я.", "heard": "Сегодня здесь ночую я"}]}
    said = qa.captions_vs_voice(tl, None, "")
    assert len(said) == 1 and said[0][1] == "ночую", "words are compared normalised («только» → «толко»)"
    assert qa.captions_vs_voice({}, None, "x") is None


def test_voice_gaps_long_pause_and_speaker_turn():
    from factory import qa
    v = {"beats": [{"text": "a"}, {"text": "b", "pause_after": 1.0}, {"text": "c"}, {"text": "d"}]}
    tl = {"beats": [{"end": 1.0}, {"end": 3.0}, {"end": 5.5}, {"end": 6.0}],
          "voice_spans": [{"start": 0, "end": 1.0, "speaker": "he"}, {"start": 2.5, "end": 3.0, "speaker": "he"},
                          {"start": 4.5, "end": 5.5, "speaker": "he"}, {"start": 5.55, "end": 6.0, "speaker": "she"}]}
    r = qa.voice_gaps(v, tl, {})
    assert not r["ok"] and "after line 1" in r["detail"] and "lines 3–4" in r["detail"]
    assert "after line 2" not in r["detail"], "a pause the scene asks for (pause_after) is allowed"


def test_music_stops_dead_at_the_cue():
    import numpy as np
    from factory import sfx, splice
    x = np.ones(splice.SR * 2, np.float32)
    y = sfx.music_cut(x, 1.0)
    assert y[int(0.9 * splice.SR)] == 1.0 and not y[int(1.05 * splice.SR):].any()
    assert sfx.music_cut(x, None) is x


def test_hook_plate_leaves_after_two_seconds():
    from factory.render import hook_plate_end, captions_ass
    assert hook_plate_end(4.2, {}) == 2.0 and hook_plate_end(0.8, {}) == 1.5 and hook_plate_end(1.7, {}) == 1.7
    ass = captions_ass({"words": []}, "Хук", 2.0, 1080, 1920, {"hook_box": "#07060f", "hook_frame": "#6d6a8c"})
    assert "HookFrame" in ass.split("[Events]")[1], "a framed banner draws its frame under the plate"


def test_viewer_heard_splits_lines_on_pauses():
    from factory import viewer
    words = [{"text": "Раз", "start": 0.0, "end": 0.4}, {"text": "два.", "start": 0.5, "end": 0.9},
             {"text": "Три", "start": 2.0, "end": 2.4}]
    lines = viewer.heard(words).splitlines()
    assert len(lines) == 2 and "Раз два." in lines[0] and lines[1].endswith("Три")
