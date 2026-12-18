"""`factory assemble`: drawers' patches merged into the storyboard with its comments kept, PARAMS.md rebuilt
from the template headers, missing sounds made, then lint, check and the sheet."""
from __future__ import annotations

import pytest
import yaml

from factory import assemble, yaml_patch
from factory.__main__ import main

SB = """id: ep
title: "Тест"            # the title of the video
# a note above the facts
facts: ["четыре"]
scenes:
  - kind: screen            # 1. HOOK
    text: "Это строка из шести обычных слов."
    place: кабинет
    sheet_t: 2.6
    visual:
      template: title
      params:
        lines: ["ОДИН"]      # the first line
        old: 1
        box: {a: 1, b: 2}
  # between the scenes
  - kind: screen            # 2. second
    text: "Вторая строка тоже из шести слов."
    place: улица
    visual:
      template: title
      params: {lines: ["ДВА"]}
"""


def test_merge_keeps_comments_order_and_changes_only_what_was_asked():
    out = yaml_patch.merge(SB, {"scenes": {0: {"sheet_t": 1.0, "cuts": 1,
                                             "visual": {"params": {"lines": ["ОДИН", "ДВА"], "old": None, "box": {"b": 5, "c": 6}, "new": 0.5}}},
                                         1: {"visual": {"params": {"speed": 2}}}}})
    for comment in ("# the title of the video", "# a note above the facts", "# 1. HOOK", "# the first line", "# between the scenes", "# 2. second"):
        assert comment in out
    data = yaml.safe_load(out)
    one, two = data["scenes"]
    assert one["sheet_t"] == 1.0 and one["cuts"] == 1 and list(one)[:4] == ["kind", "text", "place", "sheet_t"]
    assert one["visual"]["params"] == {"lines": ["ОДИН", "ДВА"], "box": {"a": 1, "b": 5, "c": 6}, "new": 0.5}
    assert two["visual"]["params"] == {"lines": ["ДВА"], "speed": 2}
    assert 'text: "Это строка из шести обычных слов."' in out and 'title: "Тест"' in out      # untouched lines stay as written
    assert len(out.splitlines()) == len(SB.splitlines()) + 1                                   # -old, +new, +cuts


def test_merge_adds_a_missing_mapping_replaces_a_block_and_refuses_what_it_cannot_do():
    out = yaml_patch.merge("a: 1\nb:\n  c: 2   # keep\n  d: [1, 2]\n", {"b": {"d": "x", "e": {"f": 1}}, "g": {"h": [1]}})
    assert yaml.safe_load(out) == {"a": 1, "b": {"c": 2, "d": "x", "e": {"f": 1}}, "g": {"h": [1]}} and "# keep" in out
    assert yaml.safe_load(yaml_patch.merge("a:\n  b:\n    c: 1\n    d: 2\ne: 3\n", {"a": {"b": 7}})) == {"a": {"b": 7}, "e": 3}
    assert yaml.safe_load(yaml_patch.merge("a: 1\r\nb: 2\r\n", {"c": "да: нет"})) == {"a": 1, "b": 2, "c": "да: нет"}
    with pytest.raises(yaml_patch.PatchError):
        yaml_patch.merge(SB, {"scenes": {7: {"sheet_t": 1}}})


def _episode(tmp_path, text=SB):
    (tmp_path / "project.yaml").write_text(yaml.safe_dump({"name": "t", "language": "ru", "rules": {"hook_max_sec": 9, "hook_max_words": 9, "min_duration_sec": 1}}), encoding="utf-8")
    (tmp_path / "scenes").mkdir()
    ep = tmp_path / "episodes" / "ep"
    (ep / "patches").mkdir(parents=True)
    (ep / "storyboard.yaml").write_text(text, encoding="utf-8")
    return ep


def test_patches_go_into_the_storyboard_and_move_to_applied(tmp_path):
    ep = _episode(tmp_path)
    (ep / "patches" / "title.yaml").write_text(
        'template: title\nscenes:\n  1: {params: {lines: ["НОВАЯ"], old: null}, sheet_t: 1.2}\n  "2": {params: {speed: 2}, sfx: ["wind"]}\nnotes: "one line"\n',
        encoding="utf-8")
    (ep / "patches" / "wb29.yaml").write_text("template: wb29\nscenes:\n  2: {params: {mode: fly}}\n", encoding="utf-8")
    (ep / "patches" / "zz.yaml").write_text("template: title\nscenes:\n  9: {params: {a: 1}}\n", encoding="utf-8")
    got = assemble.merge_patches(ep)
    assert got["merged"] == [("title.yaml", [1, 2], "one line")]
    assert [name for name, _ in got["failed"]] == ["wb29.yaml", "zz.yaml"]          # another template; no scene 9
    assert "uses template «title»" in got["failed"][0][1] and "2 scenes" in got["failed"][1][1]
    assert (ep / "patches" / "applied" / "title.yaml").exists() and not (ep / "patches" / "title.yaml").exists()
    assert (ep / "patches" / "wb29.yaml").exists()
    text = (ep / "storyboard.yaml").read_text(encoding="utf-8")
    one, two = yaml.safe_load(text)["scenes"]
    assert one["visual"]["params"] == {"lines": ["НОВАЯ"], "box": {"a": 1, "b": 2}} and one["sheet_t"] == 1.2
    assert two["visual"] == {"template": "title", "params": {"lines": ["ДВА"], "speed": 2}} and two["sfx"] == ["wind"]
    assert "# 1. HOOK" in text and "# between the scenes" in text
    # a patch may switch a scene to its template when it says so
    (ep / "patches" / "wb29.yaml").write_text("template: wb29\nscenes:\n  2: {template: wb29, params: {mode: fly}}\n", encoding="utf-8")
    assert assemble.merge_patches(ep)["merged"][0][:2] == ("wb29.yaml", [2])
    assert yaml.safe_load((ep / "storyboard.yaml").read_text(encoding="utf-8"))["scenes"][1]["visual"]["template"] == "wb29"


def test_the_header_of_a_template_is_its_leading_comment_block():
    html = ('<!DOCTYPE html><html><head><meta charset="utf-8"><!--BASE--></head><body>\n<!--INCLUDE:_px.js-->\n<script>\n'
            '// ep10: a plane over clouds.\n// PARAMS: mode: "fly" | "scoop"\n//   plates: [{lines, t}]\nconst Q = PARAMS;\n// not the header\n</script>')
    assert assemble.header(html) == '// ep10: a plane over clouds.\n// PARAMS: mode: "fly" | "scoop"\n//   plates: [{lines, t}]'
    assert assemble.header("<html><!--BASE--><script>/* PARAMS: lines[]\n   two */\nconst a = 1;</script>") == "PARAMS: lines[]\n   two"
    assert assemble.header("<html><!-- PARAMS: name --><!--BASE--><script>const a = 1;</script>") == "PARAMS: name"
    assert assemble.header("<html><!--BASE--><script>const a = 1;</script>") == ""


def test_params_md_is_rebuilt_below_the_marker_and_what_was_written_by_hand_stays(tmp_path):
    scenes = tmp_path / "scenes"
    scenes.mkdir()
    (scenes / "wb29.html").write_text("<html><!--BASE--><script>\n// PARAMS: mode\nconst a = 1;</script>", encoding="utf-8")
    (scenes / "plain.html").write_text("<html><!--BASE--><script>const a = 1;</script>", encoding="utf-8")
    (scenes / "wb29.html.bak-2026").write_text("old", encoding="utf-8")
    (scenes / "PARAMS.md").write_text("# Notes by hand\n- office: weak spots\n", encoding="utf-8")
    out = assemble.rebuild_params(tmp_path)
    text = out.read_text(encoding="utf-8")
    assert text.startswith("# Notes by hand\n- office: weak spots\n") and text.count(assemble.MARKER) == 1
    # the reference the agents read stays small: an index line per template; the whole headers are in PARAMS_full.md
    full = (scenes / "PARAMS_full.md").read_text(encoding="utf-8")
    assert "- `wb29`: PARAMS: mode" in text and "- `plain`" in text and "```" not in text and "bak" not in text
    assert "## wb29\n\n```js\n// PARAMS: mode\n```" in full and "## plain\n\n(no header comment in the template)" in full and "bak" not in full
    (scenes / "wb29.html").write_text("<html><!--BASE--><script>\n// PARAMS: mode, zoom\nconst a = 1;</script>", encoding="utf-8")
    text = assemble.rebuild_params(tmp_path).read_text(encoding="utf-8")
    full = (scenes / "PARAMS_full.md").read_text(encoding="utf-8")
    assert "PARAMS: mode, zoom" in text and text.startswith("# Notes by hand") and text.count("`wb29`") == 1
    assert "// PARAMS: mode, zoom" in full and "// PARAMS: mode\n" not in full and full.count("## wb29") == 1


def test_only_missing_earshot_sounds_are_made_and_openverse_is_never_downloaded(tmp_path, monkeypatch):
    from factory import sfx
    have = sfx.folder(tmp_path) / f"{sfx.slug('earshot:wind')}.wav"
    have.parent.mkdir(parents=True)
    have.write_bytes(b"")
    made = []

    def fake(pdir, sound, dur=None):
        made.append(sound)
        return sfx.folder(pdir) / f"{sfx.slug('earshot:' + sound)}.wav"
    monkeypatch.setattr(sfx, "make_earshot", fake)
    monkeypatch.setattr(sfx, "fit_line", lambda f, sound: "ok (z +2.1)")
    monkeypatch.setattr(sfx, "fetch_openverse", lambda *a, **k: pytest.fail("no download"))
    sb = {"scenes": [{"sfx": ["wind", {"sound": "door slam", "at": 1}]}, {"sfx": [{"sound": "door slam"}, {"sound": "rain", "source": "openverse"}]}]}
    rows = assemble.make_sounds(tmp_path, sb)
    assert made == ["door slam"]
    assert "scene 1: made" in rows[0] and "heard: ok (z +2.1)" in rows[0]
    assert rows[1].startswith("  ! scene 2: «rain» (openverse) is not in the project")


def test_assemble_runs_the_whole_step_and_fails_on_a_lint_error(tmp_path, capsys):
    ep = _episode(tmp_path)
    (ep / "patches" / "title.yaml").write_text("template: title\nscenes:\n  1: {params: {lines: ['ЧЕТЫРЕ', 'СЛОВА']}}\n", encoding="utf-8")
    assert main(["assemble", str(ep), "--t", "mid"]) == 0
    out = capsys.readouterr().out
    assert "merged: title.yaml → scenes 1" in out and "lint: ok" in out and "check: 2 scenes, 0 blocker" in out and "assemble: ok" in out
    assert (ep / "storyboard_sheet.png").exists() and (ep / "check.md").exists() and (tmp_path / "scenes" / "PARAMS.md").exists()
    (ep / "patches" / "title.yaml").write_text("template: title\nscenes:\n  2: {params: {lines: ['77 ШТУК']}}\n", encoding="utf-8")
    assert main(["assemble", str(ep / "storyboard.yaml"), "--t", "mid"]) == 1          # 77 is not in facts
    out = capsys.readouterr().out
    assert "lint: FAILED" in out and "assemble: FAILED" in out
