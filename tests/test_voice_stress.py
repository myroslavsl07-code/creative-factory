"""Which vowel is stressed (factory/voice_stress.py) and which take wins (qwen_say.choose): the models' part is played by numbers."""
import sys

import numpy as np
import pytest

from factory import voice_stress as vs


def test_marks_and_variants():
    assert vs.marks("Кыш отсюд+а, ребёнок!") == [("кыш", 1, 0), ("отсюда", 3, 2), ("ребёнок", 3, 1)]
    v = vs.variants("з+амок гор+ит")
    assert [q["stress"] for q in v] == [[0, 1], [1, 0]] and v[0]["said"] == "з+амок гор+ит" and v[1]["said"] == "зам+ок г+орит"
    assert vs.variants("ёлка")[1]["said"] == "елк+а" and vs.checked("Кыш и д+ома") == [2]


def _sound(kinds, rs, n=20):
    """frames: every kind is a direction in space, a little noise on it"""
    base = np.random.RandomState(1).normal(size=(9, 64))
    x = np.concatenate([np.repeat(base[k][None], n, 0) for k in kinds]) + rs.normal(size=(n * len(kinds), 64)) * 0.3
    return x / np.linalg.norm(x, axis=1, keepdims=True)


def test_the_nearest_sample_tells_the_stress():
    rs = np.random.RandomState(0)                                 # a word of two vowels: kinds 1 2 when the first is stressed, 3 4 when the second
    samples = [{"stress": [0], "feats": _sound([0, 1, 2, 0], rs)}, {"stress": [1], "feats": _sound([0, 3, 4, 0], rs)}]
    at = [(0.4, 1.2)]
    assert vs.margins("з+амок", at, _sound([0, 1, 2, 0], rs), samples)[0] > 0.2
    assert vs.margins("з+амок", at, _sound([0, 3, 4, 0], rs), samples)[0] < -0.2
    assert vs.margins("дом", at, _sound([0, 1, 2, 0], rs), samples) == {}


def _say():
    sys.path.insert(0, str(vs.__file__).rsplit("voice_stress", 1)[0])
    import qwen_say
    return qwen_say


def test_two_best_takes_first_the_next_only_when_both_are_wrong():
    q, seen = _say(), []
    T = lambda v, m, text=1.0: {"value": v, "text": text, "like": 0.6, "m": m}                    # noqa: E731

    def look(pairs):
        seen.append(sorted(t["value"] for _, t in pairs))
        for _, t in pairs:
            t["stress"] = {"0": t["m"]}
    todo = {"a": {}, "b": {}, "c": {}}
    pool = {"a": [T(1, .2), T(4, -.2), T(3, .1), T(2, .3)], "b": [T(5, -.2), T(6, -.3), T(4.5, .1), T(4.4, .1)], "c": [T(9, .1, text=0.5)]}
    got = q.choose(todo, pool, False, look)
    assert {k: t["value"] for k, t in got.items()} == {"a": 3, "b": 4.5} and seen == [[3, 4, 5, 6], [4.4, 4.5]]
    # nobody is right: said again, and in the last round the least wrong one
    pool = {"a": [T(2, -.2), T(1, -.1)]}
    assert q.choose({"a": {}}, pool, False, look) == {} and q.choose({"a": {}}, pool, True, look)["a"]["value"] == 1
    # without the check the best one wins, as before
    assert q.choose({"a": {}}, {"a": [T(2, -.2), T(3, -.1)]}, False, None)["a"]["value"] == 3


def test_a_handful_too_big_for_the_card_is_halved():
    q, tried, cleared = _say(), [], []

    def go(part):
        tried.append(len(part))
        if sum(part) > 10:
            raise MemoryError
        return [x * 2 for x in part]
    assert q.handfuls(go, [1, 1, 1, 1, 9, 2, 1, 1, 3], 4, MemoryError, lambda: cleared.append(1)) == [2, 2, 2, 2, 18, 4, 2, 2, 6]
    assert tried == [4, 4, 2, 1, 1, 2, 1] and len(cleared) == 2
    with pytest.raises(MemoryError):
        q.handfuls(go, [11], 4, MemoryError)


def test_a_voice_behind_a_door_loses_its_highs_and_keeps_its_length():
    q = _say()
    t = np.arange(q.SR) / q.SR
    low, high = np.sin(2 * np.pi * 300 * t), np.sin(2 * np.pi * 5000 * t)
    rms = lambda x: float(np.sqrt(np.mean(x ** 2)))                              # noqa: E731
    assert len(q.behind(low, 1500)) == len(low)
    assert rms(q.behind(low, 1500, ())) > 0.95 * rms(low) and rms(q.behind(high, 1500, ())) < 0.05 * rms(high)
