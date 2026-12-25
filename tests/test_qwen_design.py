"""Voices out of descriptions (factory/qwen_design.py): which samples are refused and which one wins; no model needed."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "factory"))
import qwen_design as d  # noqa: E402

A, B = np.eye(8)[0], np.eye(8)[1]
MEAN = np.zeros(8)


def take(**k):
    return {"text": 1.0, "heard": "", "stress": {"0": 0.1}, "noise": 60.0, "pitch": 120.0, "range": 14.0, "print": B, **k}


def test_every_fault_is_named():
    y = {"text": "Замок закрыт.", "pitch": [90, 150]}
    ok = lambda t, **k: d.faults(t, {**y, **k}, {"master": A}, MEAN)                              # noqa: E731
    assert ok(take()) == []
    assert "Замок" in ok(take(stress={"0": -0.1}))[0] and "words" in ok(take(text=0.9))[0] and "noise" in ok(take(noise=20.0))[0]
    assert "Hz" in ok(take(pitch=200.0))[0] and "like master" in ok(take(print=A))[0]
    assert ok(take(print=A + B)) != [] and ok(take(print=A + B), near=0.8) == []


def test_the_livelier_and_the_less_alike_one_wins():
    r = lambda t: d.rank(t, {"master": A}, MEAN)                                                  # noqa: E731
    assert r(take()) > r(take(range=6.0)) and r(take()) > r(take(print=A + 3 * B))


def test_a_voice_is_never_written_over(tmp_path):
    (tmp_path / "x.wav").write_bytes(b"new")
    (tmp_path / "x.yaml").write_text("text: a", encoding="utf-8")
    d.put(tmp_path / "voices", "x", tmp_path / "x.wav", tmp_path / "x.yaml", MEAN, A)
    assert sorted(p.name for p in (tmp_path / "voices").iterdir()) == ["x.npz", "x.wav", "x.yaml"]
    with pytest.raises(SystemExit, match="already"):
        d.put(tmp_path / "voices", "x", tmp_path / "x.wav", tmp_path / "x.yaml", MEAN, A)
