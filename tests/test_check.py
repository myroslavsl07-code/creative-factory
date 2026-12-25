"""`factory check`: the picture checks. The pure parts on synthetic frames and boxes; then real scenes in a
headless browser (a black frame, a frozen scene, a plate in the caption band, a text wider than its box)."""
from __future__ import annotations

import numpy as np
import pytest
import yaml

from factory import check
from factory.__main__ import main

W, H, BAND = 1080, 1920, (0.66, 0.74)


def codes(found):
    return [c for c, _ in found]


def picture(seed=0, h=96, w=54):
    """A frame with detail in it: blocks of different tones."""
    rng = np.random.default_rng(seed)
    return np.kron(rng.integers(40, 220, (h // 6, w // 6)), np.ones((6, 6))).astype(np.uint8)


# --- frames -----------------------------------------------------------------------------------

def test_a_black_frame_is_a_blocker_and_a_dark_frame_with_a_bright_thing_is_fine():
    black = np.full((96, 54), 3, dtype=np.uint8)
    assert codes(check.light_findings([check.frame_stats(black)] * 5)) == ["black_frame"]
    assert check.SEVERITY["black_frame"] == "blocker"
    space = np.full((96, 54), 15, dtype=np.uint8)
    space[40:52, 20:32] = 190                      # a small Earth: 2.8% of the frame stands out
    assert check.light_findings([check.frame_stats(space)] * 5) == []
    water = (np.full((96, 54), 22) + np.random.default_rng(1).integers(0, 9, (96, 54))).astype(np.uint8)
    water[50, 27] = 120                            # «near-black water with a barely visible dot»
    assert codes(check.light_findings([check.frame_stats(water)] * 5)) == ["dark_frame"]


def test_one_flat_colour_is_blank_and_one_dark_moment_of_a_scene_is_not_a_finding():
    grey = np.full((96, 54), 128, dtype=np.uint8)
    assert codes(check.light_findings([check.frame_stats(grey)] * 4)) == ["blank_frame"]
    fade_in = [check.frame_stats(np.full((96, 54), 3, dtype=np.uint8))] + [check.frame_stats(picture())] * 9
    assert check.light_findings(fade_in) == []


def test_a_frozen_scene_is_found_only_when_it_is_long_and_nothing_moves():
    still = [picture()] * 60
    assert codes(check.motion_findings(still, 2.4)) == ["frozen"]
    assert check.motion_findings(still, 1.6) == []              # a short shot may stand
    moving = [np.roll(picture(), k // 4, axis=1) for k in range(60)]
    assert "frozen" not in codes(check.motion_findings(moving, 2.4))


def test_a_cut_is_fine_when_declared_a_flash_is_fine_a_glitch_and_a_shake_are_not():
    a, b = picture(1), picture(2)
    cut = [a] * 20 + [b] * 20
    assert codes(check.motion_findings(cut, 1.6, cuts=0)) == ["jump"]
    assert check.motion_findings(cut, 1.6, cuts=1) == []
    assert codes(check.motion_findings([a] * 40, 1.6, cuts=1)) == ["cuts_missing"]
    flash = [a // 3] * 20 + [np.full_like(a, 250)] + [np.clip(a // 3 + 200 - 10 * k, 0, 255).astype(np.uint8) for k in range(20)]
    assert check.motion_findings(flash, 1.6) == []
    glitch = [a] * 20 + [b] * 2 + [a] * 20
    assert codes(check.motion_findings(glitch, 1.6)) == ["glitch"]
    half = a.copy()
    half[:, :8] = 255 - half[:, :8]                 # 15% of the frame flips there and back, four times
    shake = ([a] * 5 + [half] * 2) * 4 + [a] * 5
    assert codes(check.motion_findings(shake, 1.3)) == ["shake"]


def test_the_end_of_the_drawn_world_is_an_edge_with_nothing_drawn_beside_it():
    rng = np.random.default_rng(3)
    world = np.kron(rng.integers(60, 200, (48, 27)), np.ones((40, 40))).astype(np.uint8)[:H, :W]
    bare = world.copy()
    bare[:, :200] = np.linspace(24, 34, 200).astype(np.uint8)        # bare canvas under a soft vignette
    found = check.edge_findings(bare)
    assert codes(found) == ["world_edge"] and "x 200 px" in found[0][1]
    assert check.edge_findings(world) == []                            # block edges are short: no full-height line
    crack = world.copy()
    crack[:, 500:560] = 10                                             # a drawn crack between two rock walls
    assert check.edge_findings(crack) == []
    horizon = world.copy()
    horizon[:700] = np.linspace(150, 200, 700).astype(np.uint8)[:, None]   # a sky gradient over a straight horizon
    assert check.edge_findings(horizon) == []
    strip = world.copy()
    strip[-120:] = 27                                                  # one flat colour under the world
    assert "bottom" in check.edge_findings(strip)[0][1]


# --- boxes ------------------------------------------------------------------------------------

def test_plates_out_of_the_frame_in_the_caption_band_and_on_each_other():
    ok = {"s": "ВСЁ — В ВЕНУ", "box": (300.0, 150.0, 480.0, 120.0)}
    assert check.plate_findings([ok], W, H, BAND) == []
    wide = {"s": "ДЛИННАЯ", "box": (-765.0, 150.0, 1825.0, 120.0)}
    low = {"s": "НИЗКО", "box": (300.0, 1300.0, 480.0, 120.0)}
    over = {"s": "СВЕРХУ", "box": (500.0, 200.0, 300.0, 120.0)}
    tight = {"s": "ТЕСНО", "box": (300.0, 500.0, 200.0, 80.0), "text": (280.0, 510.0, 260.0, 60.0)}
    assert codes(check.plate_findings([wide], W, H, BAND)) == ["plate_off_frame"]
    assert codes(check.plate_findings([low], W, H, BAND)) == ["plate_in_captions"]
    assert codes(check.plate_findings([ok, over], W, H, BAND)) == ["plates_overlap"]
    assert codes(check.plate_findings([tight], W, H, BAND)) == ["text_outside"]


def test_canvas_plates_come_in_grid_units_and_are_scaled_to_the_frame():
    snap = {"grid": [216, 384], "canvas": [{"s": "ПЛАШКА", "box": [60, 262, 96, 24]}], "dom": [], "boxes": None}
    plates = check.snapshot_plates(snap, W, H)
    assert plates[0]["box"] == (300.0, 1310.0, 480.0, 120.0)
    assert codes(check.plate_findings(plates, W, H, BAND)) == ["plate_in_captions"]


def test_the_scene_boxes_hook_hero_feet_and_texts():
    good = {"grid": [216, 384], "hero": [40, 120, 50, 180], "heroFeetY": 300, "floorY": 301,
            "text": [{"s": "ВЕНА", "box": [120, 60, 40, 12], "inside": [110, 50, 80, 60]}]}
    assert check.box_findings(good, W, H, BAND) == []
    assert codes(check.box_findings({**good, "hero": [-6, 120, 50, 180]}, W, H, BAND)) == ["hero_cropped"]
    assert check.box_findings({**good, "hero": [-6, 120, 50, 180], "heroCrop": True}, W, H, BAND) == []
    found = check.box_findings({**good, "heroFeetY": 292}, W, H, BAND)
    assert codes(found) == ["feet_off_floor"] and "hangs above" in found[0][1]
    assert codes(check.box_findings({**good, "heroFeetY": 262, "floorY": 262}, W, H, BAND)) == ["feet_in_captions"]
    assert codes(check.box_findings({**good, "hero": [90, 250, 14, 34]}, W, H, BAND)) == ["hero_in_captions"]
    wide = {"grid": [216, 384], "text": [{"s": "ОЧЕНЬ ДЛИННАЯ СТРОКА", "box": [100, 60, 120, 12], "inside": [110, 50, 80, 60]}]}
    assert codes(check.box_findings(wide, W, H, BAND)) == ["text_outside"]


def test_digits_and_latin_on_a_plate_and_lint_is_not_repeated():
    found = check.text_findings(["СЕМИПАЛАТИНСК · 1949", "VELA", "ВЕНА"], "ru", "words")
    assert codes(found) == ["plate_digits", "plate_latin"]
    assert check.text_findings(["VELA 2"], "en", None) == []
    assert check.text_findings(["СЕМИПАЛАТИНСК · 1949"], "ru", "words", known="lint: цифры на плашке «СЕМИПАЛАТИНСК · 1949»") == []


# --- real scenes in the browser ---------------------------------------------------------------

PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><!--BASE-->
<style>html, body {{ margin: 0; background: #000; }} canvas {{ position: absolute; left: 0; top: 0; }}
.plt {{ position: absolute; background: #eee; color: #111; font: 60px Arial; white-space: nowrap; }}</style></head>
<body><canvas id="c" width="1080" height="1920"></canvas>{body}
<script>
// {about}
const g = document.getElementById("c").getContext("2d");
function world(t) {{                                // a room: tones, blocks, something that moves with t
  for (let y = 0; y < 16; y++) for (let x = 0; x < 9; x++) {{ g.fillStyle = `hsl(${{(x * 37 + y * 53) % 360}} 40% ${{30 + ((x + y) % 5) * 10}}%)`; g.fillRect(x * 120, y * 120, 120, 120); }}
  g.fillStyle = "#fff"; g.fillRect(100 + 300 * t, 700, 160, 160);
}}
{code}
</script></body></html>"""

SCENES = {
    "good": ("a moving picture", "", "window.renderAt = (t) => world(t);"),
    "black": ("nothing is drawn", "", "window.renderAt = (t) => {};"),
    "still": ("a picture that never moves", "", "window.renderAt = (t) => world(0);"),
    "band": ("a plate in the caption band", '<div class="plt" style="left:300px; top:1320px; width:480px; height:120px">ПЛАШКА</div>',
             "window.renderAt = (t) => world(t);"),
    "wide": ("a text wider than its box", '<div class="plt" style="left:400px; top:300px; width:200px; height:90px">ОЧЕНЬ ДЛИННЫЙ ТЕКСТ ПЛАШКИ</div>',
             "window.renderAt = (t) => world(t);"),
    "boxes": ("the scene says what it drew", "",
              "window.renderAt = (t) => world(t);\n"
              "window.sceneBoxes = (t) => ({ hero: [-40, 600, 300, 900], heroFeetY: 1480, floorY: 1500,\n"
              "  text: [{ s: 'ВЕНА', box: [500, 200, 400, 60], inside: [520, 180, 300, 120] }] });"),
    "broken": ("a scene that throws", "", "window.renderAt = (t) => { nothingHere(t); };"),
}
LINE = "Это строка из шести обычных слов."      # 6 words: a 3 s scene


@pytest.fixture(scope="module")
def episode(tmp_path_factory):
    root = tmp_path_factory.mktemp("proj")
    (root / "project.yaml").write_text(yaml.safe_dump({"name": "t", "language": "ru", "look": {"numbers_on_plates": "words"},
                                                       "rules": {"hook_max_sec": 9, "hook_max_words": 9}}, allow_unicode=True), encoding="utf-8")
    (root / "scenes").mkdir()
    for name, (about, body, code) in SCENES.items():
        (root / "scenes" / f"{name}.html").write_text(PAGE.format(about=about, body=body, code=code), encoding="utf-8")
    ep = root / "episodes" / "ep"
    ep.mkdir(parents=True)
    sb = {"id": "ep", "facts": [], "scenes": [{"kind": "screen", "text": LINE, "visual": {"template": n, "params": {}}} for n in SCENES]}
    (ep / "storyboard.yaml").write_text(yaml.safe_dump(sb, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return ep / "storyboard.yaml"


def test_check_finds_the_known_defects_on_live_scenes(episode, capsys):
    res = check.run(episode, workers=3)
    by = {}
    for f in res["findings"]:
        by.setdefault(f["template"], []).append(f["code"])
    assert "good" not in by
    assert by["black"] == ["black_frame"]
    assert by["still"] == ["frozen"]
    assert by["band"] == ["plate_in_captions"]
    assert by["wide"] == ["text_outside"]
    assert sorted(by["boxes"]) == ["feet_off_floor", "hero_cropped", "text_outside"]
    assert by["broken"] == ["no_render"]
    assert not res["ok"] and res["count"]["blocker"] == 2
    md = (episode.parent / "check.md").read_text(encoding="utf-8")
    assert "scene 2 [black.html] blocker: a black frame" in md and "Not checked by code" in md
    # the command prints the same lines and fails on a blocker; without the blockers it passes
    assert main(["check", str(episode), "--scenes", "2,4", "--t", "mid"]) == 1
    out = capsys.readouterr().out
    assert "scene 2 [black.html] blocker: a black frame" in out and "scene 4 [band.html] important: plate «ПЛАШКА» is in the caption band" in out
    assert main(["check", str(episode), "--scenes", "1,3-5"]) == 0
    assert main(["check", str(episode), "--scenes", "1,3-5", "--strict"]) == 1
    assert (episode.parent / "check_fix.md").exists()


def test_caption_band_follows_theme_margin():
    from factory.render import caption_band
    assert caption_band(None) is None and caption_band({}) is None
    assert caption_band({"margin_v": 0.27}) == [0.66, 0.74]     # the default height gives the default band
    assert caption_band({"margin_v": 0.09}) == [0.84, 0.92]     # captions moved down: the band moves with them


def test_project_hook_false_turns_off_the_hook_plate():
    from factory import storyboard
    sb = storyboard.load("projects/lights-on/episodes/lighttest/storyboard.yaml")
    assert sb.get("hook_title") is False
