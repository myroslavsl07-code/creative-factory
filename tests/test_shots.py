"""One shot across several lines (factory/shots.py, user 20.12.2026)."""
from factory import shots


def _b(shot, **params):
    return {"kind": "screen", "visual": {"template": "workshop", **({"shot": shot} if shot else {}), "params": params}}


def test_lines_of_one_shot_share_a_clock_and_one_even_move():
    beats = [_b("news", holo={"kind": "news", "t0": 0}, move={"from": [-10, 0], "to": [10, 0]}),
             _b("news", holo={"kind": "news", "t0": 0, "tickT": 0}),
             _b("news", holo={"kind": "stage", "t0": 0}),
             _b(None, move={"from": [0, 0], "to": [5, 0], "dur": 9})]
    v = shots.link({"beats": beats}, [3.0, 2.5, 4.0, 2.0])
    p = [b["visual"]["params"] for b in v["beats"]]
    assert [x.get("_shotT") for x in p] == [0.0, 3.0, 5.5, None]
    assert p[1]["move"] == p[2]["move"] == {"from": [-10, 0], "to": [10, 0], "t0": 0.0, "dur": 9.5, "lin": True}
    assert p[1]["holo"]["t0"] < 0            # the hologram is already there: no second entrance
    assert p[1]["holo"]["tickT"] == 3.0      # its ticker starts with the line, on the shot's clock
    assert p[2]["holo"]["t0"] == 5.5         # a new kind of hologram does appear
    assert p[3]["move"]["dur"] == 2.0 and p[3]["move"]["lin"]   # a one-line fly-over runs to the cut


def test_scenes_without_a_shot_are_left_alone():
    beats = [_b(None, x=1), _b(None, x=2)]
    assert shots.groups(beats) == []
    assert shots.link({"beats": beats}, [1.0, 1.0])["beats"] == beats


def test_the_look_of_the_place_holds_for_the_whole_shot():
    beats = [_b("work", vig=0.8), _b("work"), _b("work", vig=0.5)]
    p = [b["visual"]["params"] for b in shots.link({"beats": beats}, [1.0, 1.0, 1.0])["beats"]]
    assert [x["vig"] for x in p] == [0.8, 0.8, 0.5]


def test_a_series_episode_must_end_with_to_be_continued():
    from factory import storyboard

    def lint(last_text, **extra):
        sb = {"id": "x", "_lint": {"series": True}, **extra, "scenes": [
            {"kind": "screen", "text": "Раз.", "visual": {"template": "graveyard", "params": {}}},
            {"kind": "screen", "text": last_text, "visual": {"template": "graveyard", "params": {}}}]}
        return " ".join(storyboard.lint(storyboard.to_variant(sb), sb)["issues"])
    assert "продолжение будет" in lint("Мечты иногда сбываются.")
    assert "продолжение будет" not in lint("Продолжение — в следующей серии.")
    assert "продолжение будет" not in lint("Конец.", last_episode=True)


def test_a_walkers_own_move_and_lists_of_times_run_on_the_shot_clock():
    cast = [{"who": "gang", "u": 0.5, "move": {"u1": 0.1, "t0": 0.0, "t1": 1.5}, "riseT": [0.5, 3.0]}]
    beats = [_b("chase", depth={"cast": []}, move={"from": [0, 0], "to": [9, 0]}), _b("chase", depth={"cast": cast})]
    p = shots.link({"beats": beats}, [2.0, 2.0])["beats"][1]["visual"]["params"]
    q = p["depth"]["cast"][0]
    assert q["move"] == {"u1": 0.1, "t0": 2.0, "t1": 3.5} and q["riseT"] == [2.5, 5.0]
    assert p["move"]["t0"] == 0.0 and p["move"]["dur"] == 4.0
