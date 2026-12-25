"""Captions in the colour of the speaker (theme `captions.speakers`): the names live in the project, the engine knows none."""
from factory import render

COLORS = {"text": "#ffffff", "highlight": "#00ff00", "speakers": {"ghost": {"text": "#7ff0ff", "highlight": "#e8eaf0"}, "door": "#aab4c8"}}
WORDS = [{"text": t, "start": i, "end": i + 0.9} for i, t in enumerate(["Кто", "здесь?", "Не", "вертись.", "Занято."])]
BEATS = [{"text": "Кто здесь?", "speaker": "hero"}, {"text": "Не вертись.", "speaker": "ghost"}, {"text": "Занято.", "speaker": "door"}]
TIMES = [{"start": 0, "end": 2}, {"start": 2, "end": 4}, {"start": 4, "end": 5}]
SPANS = [{**t, "speaker": b["speaker"]} for t, b in zip(TIMES, BEATS)]


def _said(timeline, colors, beats=None):
    ass = render.captions_ass({"words": WORDS, "beats": TIMES, **timeline}, "", 0.0, 1080, 1920, colors, beats)
    return [x.split(",,0,0,0,,")[1] for x in ass.splitlines() if x.startswith("Dialogue")]


def test_every_speaker_has_his_colour():
    want = ["{\\c&H0000FF00&}Кто{\\c&H00FFFFFF&} здесь?", "Кто {\\c&H0000FF00&}здесь?{\\c&H00FFFFFF&}",
            "{\\c&H00F0EAE8&}Не{\\c&H00FFFFFF&} {\\c&H00FFF07F&}вертись.{\\c&H00FFFFFF&}",
            "{\\c&H00FFF07F&}Не{\\c&H00FFFFFF&} {\\c&H00F0EAE8&}вертись.{\\c&H00FFFFFF&}", "{\\c&H00C8B4AA&}Занято.{\\c&H00FFFFFF&}"]          # one word: still his colour
    assert _said({"voice_spans": SPANS}, COLORS) == want
    assert _said({}, COLORS, BEATS) == want                                  # the voice does not tell who speaks: the scenes do


def test_two_speakers_in_one_scene():
    spans = [{"start": 0, "end": 1, "speaker": "hero"}, {"start": 1, "end": 5, "speaker": "door"}]
    assert "{\\c&H00C8B4AA&}здесь?" in _said({"voice_spans": spans}, COLORS, BEATS)[0]


def test_without_speakers_nothing_changes():
    plain = {k: v for k, v in COLORS.items() if k != "speakers"}
    assert _said({"voice_spans": SPANS}, plain) == _said({}, plain) and all("C8B4AA" not in x and "FFF07F" not in x for x in _said({}, plain))
