"""novel (import + split into episodes), cast.yaml and generated pixel characters: offline, no models, a few seconds."""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

import numpy as np
import yaml

from factory import cast, novel, pixelchar


def _project(tmp_path: Path) -> Path:
    p = tmp_path / "proj"
    p.mkdir(parents=True)
    (p / "project.yaml").write_text("name: t\nslug: t\nlanguage: ru\nnovel: {episode_sec: [60, 180], compression: 4}\n", encoding="utf-8")
    return p


def _book(tmp_path: Path, chapters: int = 6, paras: int = 40) -> Path:
    lines = []
    for c in range(1, chapters + 1):
        lines += [f"Глава {c}. Заголовок {c}", ""]
        for i in range(paras):
            if i % 7 == 3:
                lines += [f"— Ты куда, Ли Яо? — спросил Толстяк Лян{'?' if i % 2 else '.'}", "", "— Туда, — ответил он.", ""]
            lines += ["Ли Яо " + " ".join(["шёл по кладбищу артефактов"] * 6) + ".", ""]
            if i == paras // 2:
                lines += ["* * *", ""]
    f = tmp_path / "book.txt"
    f.write_text("\n".join(lines), encoding="utf-8")
    return f


def test_import_txt_finds_chapters_and_breaks(tmp_path):
    p = _project(tmp_path)
    r = novel.import_book(p, str(_book(tmp_path)), log=lambda *a: None)
    assert r["chapters"] == 6 and r["first"] == 1 and r["last"] == 6
    title, paras = novel.chapter_paras(p, 2)
    assert title.startswith("Глава 2") and novel.BREAK in paras


def test_split_keeps_episodes_in_range_and_never_cuts_a_dialogue(tmp_path):
    p = _project(tmp_path)
    novel.import_book(p, str(_book(tmp_path)), log=lambda *a: None)
    r = novel.split(p)
    data = json.loads((p / "novel" / "episodes.json").read_text(encoding="utf-8"))
    assert r["episodes"] == len(data["episodes"]) >= 6
    for e in data["episodes"][:-1]:
        assert 60 <= e["est_sec"] <= 180 * 1.15, e
        last = e["parts"][-1]
        _, paras = novel.chapter_paras(p, last["ch"])
        nxt = paras[last["to"] + 1] if last["to"] + 1 < len(paras) else None
        assert not (nxt and novel._dialogue(paras[last["to"]]) and novel._dialogue(nxt)), "cut inside a dialogue"
    assert "novel:split:begin" in (p / "series.md").read_text(encoding="utf-8")


def test_made_episodes_never_move(tmp_path):
    p = _project(tmp_path)
    novel.import_book(p, str(_book(tmp_path)), log=lambda *a: None)
    novel.split(p)
    first = json.loads((p / "novel" / "episodes.json").read_text(encoding="utf-8"))["episodes"][:2]
    (p / "episodes" / "ep01").mkdir(parents=True)
    (p / "episodes" / "ep02").mkdir()
    novel.split(p, lo=40, hi=90)
    again = json.loads((p / "novel" / "episodes.json").read_text(encoding="utf-8"))["episodes"][:2]
    assert [e["parts"] for e in again] == [e["parts"] for e in first] and all(e["locked"] for e in again)


def test_chapter_mode_one_chapter_one_episode(tmp_path):
    p = _project(tmp_path)
    novel.import_book(p, str(_book(tmp_path, chapters=4, paras=18)), log=lambda *a: None)
    novel.split(p, lo=30, hi=400, mode="chapter")
    eps = json.loads((p / "novel" / "episodes.json").read_text(encoding="utf-8"))["episodes"]
    assert [e["parts"][0]["ch"] for e in eps] == [1, 2, 3, 4] and all(e["cut"] == "chapter_end" for e in eps)


def test_saved_site_folder_and_epub(tmp_path):
    site = tmp_path / "site"
    site.mkdir()
    for n in (1, 2, 10):
        (site / f"chapter-{n}.html").write_text(
            f"<html><body><nav><a>Next Chapter</a></nav><div><h1>Chapter {n}: T</h1><p>{'Li Yao ran on. ' * 8}</p>"
            f"<p>Next Chapter</p></div><div class=c><p>nice</p></div></body></html>", encoding="utf-8")
    p = _project(tmp_path)
    r = novel.import_book(p, str(site), log=lambda *a: None)
    assert (r["first"], r["last"], r["chapters"]) == (1, 10, 3)
    assert "Next Chapter" not in (p / "novel" / "chapters" / "0010.md").read_text(encoding="utf-8")
    ep = tmp_path / "b.epub"
    with zipfile.ZipFile(ep, "w") as z:
        z.writestr("META-INF/container.xml", '<container><rootfiles><rootfile full-path="o/c.opf"/></rootfiles></container>')
        z.writestr("o/c.opf", '<package><manifest><item id="a" href="1.xhtml"/></manifest><spine><itemref idref="a"/></spine></package>')
        z.writestr("o/1.xhtml", "<html><body><h2>Chapter 1</h2><p>One two three four five six seven.</p>"
                                "<h2>Chapter 2</h2><p>Eight nine ten eleven twelve thirteen.</p></body></html>")
    assert novel.import_book(_project(tmp_path / "e"), str(ep), log=lambda *a: None)["chapters"] == 2


def _with_cast(p: Path) -> None:
    (p / "cast.yaml").write_text(yaml.safe_dump({
        "characters": {"liyao": {"name": "Ли Яо", "aliases": ["Стервятник"], "role": "hero",
                                 "look": {"build": "lean", "height": 60, "hair": {"style": "spiky", "color": "#222233"}},
                                 "outfits": [{"from_chapter": 1, "name": "мусорщик", "look": {"top": {"style": "jacket", "color": "#c3d0e2"}}},
                                             {"from_chapter": 5, "name": "форма", "about": "школьная форма",
                                              "look": {"top": {"style": "robe", "color": "#2e3d58"}}}]},
                       "leung": {"name": "Толстяк Лян", "role": "main", "sprite": "rig"}},
        "locations": {"graveyard": {"name": "Кладбище артефактов", "scene": "graveyard"}}}, allow_unicode=True), encoding="utf-8")


def test_cast_who_and_outfit_by_chapter(tmp_path):
    p = _project(tmp_path)
    _with_cast(p)
    c = cast.load(p)
    w = cast.who(c, "Ли Яо и Толстяк Лян на Кладбище артефактов. Стервятник смеялся. Ляну не до смеха.", 6)
    assert [i for i, _, _ in w["characters"]] == ["liyao", "leung"]
    assert w["characters"][0][2] == 2 and w["locations"][0][0] == "graveyard"
    assert cast.outfit_at(c["characters"]["liyao"], 4)[1]["name"] == "мусорщик"
    assert cast.outfit_at(c["characters"]["liyao"], 5)[1]["name"] == "форма"
    assert "школьная форма" in "\n".join(cast.who_md(w))


def test_generated_sheets_are_pixel_art_and_deterministic(tmp_path):
    p = _project(tmp_path)
    _with_cast(p)
    r = cast.sprites(p)
    sheet = p / "assets" / "cast" / "liyao" / "outfit1.png"
    assert sheet.exists() and r["characters"] == 1 and (p / "scenes" / "_cast.js").exists()
    look = cast.look_at(cast.load(p)["characters"]["liyao"], 6)
    a = pixelchar.frame(look, pixelchar.Palette({}), "talk", 1, "s")
    b = pixelchar.frame(look, pixelchar.Palette({}), "talk", 1, "s")
    assert np.array_equal(a, b)
    alpha = a[..., 3]
    assert set(np.unique(alpha)) <= {0, 255}                  # crisp pixels, no anti-aliasing
    assert len({tuple(x) for x in a[alpha > 0][:, :3]}) <= 40  # a small palette
    js = (p / "scenes" / "_cast.js").read_text(encoding="utf-8")
    assert "castActor" in js and '"from": 5' in js


def test_cast_check_flags_unknown_speakers(tmp_path):
    p = _project(tmp_path)
    _with_cast(p)
    ep = p / "episodes" / "ep01"
    ep.mkdir(parents=True)
    (ep / "storyboard.yaml").write_text(yaml.safe_dump({"id": "ep01", "chapter": 2, "scenes": [
        {"text": "a", "speaker": "leung", "visual": {"template": "x", "params": {"cast": [{"who": "liyao"}]}}},
        {"text": "b", "speaker": "zina"}]}), encoding="utf-8")
    issues = cast.check(ep / "storyboard.yaml")
    assert any("zina" in i for i in issues) and any("liyao" in i and "sprite" in i for i in issues)


def test_generated_props_weapons_and_things(tmp_path):
    p = _project(tmp_path)
    (p / "cast.yaml").write_text(yaml.safe_dump({"props": {
        "black_wing": {"name": "Чёрное Крыло", "look": {"kind": "sword", "length": 46, "blade": "#222233", "guard": "wings", "rust": 0.3, "nicks": 3}},
        "spear": {"name": "копьё", "look": {"kind": "spear", "length": 60}},
        "elixir": {"name": "эликсир", "look": {"kind": "bottle", "shape": "gourd", "glow": True}},
        "talisman": {"name": "талисман", "look": {"kind": "talisman", "glyph": 2}},
        "note": {"name": "без вида"}}}, allow_unicode=True), encoding="utf-8")
    r = cast.sprites(p)
    assert r["props"] == 4 and (p / "assets" / "cast" / "_props" / "black_wing.png").exists()
    for look in ({"kind": "sword", "guard": "wings"}, {"kind": "cube", "on": 1}, {"kind": "crystal"}, {"kind": "book"}, {"kind": "saber", "glow": "glow"}):
        a = pixelchar.prop_frame(look, pixelchar.Palette({}), 1, "x")
        assert a[..., 3].any() and set(np.unique(a[..., 3])) <= {0, 255}
    js = (p / "scenes" / "_cast.js").read_text(encoding="utf-8")
    assert "castProp" in js and '"black_wing"' in js
