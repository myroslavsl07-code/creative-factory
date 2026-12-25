"""The template that draws a whole shot itself (factory/stage2.py) inside the factory: nobody shifts its phrases, lint does not read its names."""
from factory import shots, stage2, storyboard


def _beat(text, params, shot="a", **kw):
    return {"role": "scene1", "kind": "screen", "text": text, "visual": {"template": "stage2", "shot": shot, "params": params}, **kw}


def test_the_phrases_of_a_shot_keep_their_own_seconds():
    beats = [_beat("Раз.", {"t": 0.0, "_mouth": "12"}, speaker="li_yao"), _beat("Два.", {"t": 0.5, "move": {"from": 0}, "_mouth": "34"})]
    linked = shots.link({"beats": beats}, [2.0, 3.0])["beats"]
    assert linked == beats                                                     # not shifted, no even move, no «was already there»
    out = stage2.expand(linked, [2.0, 3.0])
    p = out[1]["visual"]["params"]
    assert p["_shotT"] == 2.0 and p["_shot"] == {"i": 1, "n": 2, "dur": 5.0}
    assert [(z["T"], z["mouth"], z["spk"]) for z in p["_parts"]] == [(0.0, "12", "li_yao"), (2.0, "34", None)]
    assert p["_parts"][1]["params"] == {"t": 0.5, "move": {"from": 0}}


def test_another_template_is_linked_as_before():
    b = [{"kind": "screen", "visual": {"template": "kino", "shot": "a", "params": {"t": 0.5}}} for _ in range(2)]
    out = shots.link({"beats": b}, [2.0, 3.0])["beats"]
    assert out[1]["visual"]["params"]["t"] == 2.5 and out[1]["visual"]["params"]["_shotT"] == 2.0


def test_lint_does_not_take_names_of_poses_for_numbers_on_the_screen():
    def issues(template):
        v = {"id": "v01", "hook_title": False, "beats": [_beat("Раз.", {"cast": [{"pose": "elbow5N"}]})]}
        v["beats"][0]["visual"]["template"] = template
        return [x for x in storyboard.lint(v, {"scenes": [{"text": "Раз."}]})["issues"] if "екрані" in x]
    assert issues("kino") and not issues("stage2")
