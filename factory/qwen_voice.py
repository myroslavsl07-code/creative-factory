"""The free voices that act (Qwen3-TTS) for project storyboards: $0, on the graphics card.

The engine lives outside the repo, in its own environment (`voice.draft.home`: venv, VoiceDesign, Base), so this module only writes a
job, hands it to the one process that has the graphics card (factory/gpu_queue.py; it runs factory/qwen_say.py there) and turns the answer into
the usual timeline.

    voice:
      draft: {engine: qwen, home: F:/qwen-tts, narrator: narrator, gap_sec: 0.32}
      speakers: {li_yao: {}, leung: {voice: leung}}          # who may speak; `voice` = the file name in assets/voices/

`double: {voice: li_yao, lowpass: 1500}` is the same man behind a thick door: nothing above 1500 Hz, a short echo.
A hero's voice is `assets/voices/<name>.wav` (a sample of 5-12 s) and `<name>.yaml` (`text`: what the sample says, `describe`: who he is, in
English). How a line is acted: `voice_direct` of the scene, in English («stunned and guilty, a long awkward pause after «Ой»»).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from . import gpu_queue
from .common import ROOT, load_yaml
from .espeech_voice import timeline_of
from .voice import spoken_of


def python_of(voice: dict) -> Path:
    home = Path(voice.get("home") or os.environ.get("VC_QWEN_DIR") or ROOT / "models" / "qwen-tts")
    return home / "venv" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")


def homes() -> list[str]:
    """The engine folders the projects of this repo use (for `doctor`)."""
    out = set()
    for f in (ROOT / "projects").glob("*/project.yaml"):
        d = ((load_yaml(f) or {}).get("voice") or {}).get("draft") or {}
        if d.get("engine") == "qwen":
            out.add(str(python_of(d).parent.parent.parent))
    return sorted(out)


def available(voice: dict) -> bool:
    home = python_of(voice).parent.parent.parent
    return python_of(voice).exists() and all((home / d / "model.safetensors").exists() for d in ("VoiceDesign", "Base"))


def voices(voice: dict) -> dict:
    """{speaker: {wav, text, describe, prints?}} of the project: the narrator and everybody in `voice.speakers`."""
    d = Path(voice["_project_dir"]) / "assets" / "voices"
    who = {voice.get("narrator", "narrator"): voice.get("narrator", "narrator")}
    spk = voice.get("speakers") or {}
    who |= {name: (s or {}).get("voice", name) for name, s in spk.items()}
    out = {}
    for name, file in who.items():
        if (d / f"{file}.yaml").is_file() and (d / f"{file}.wav").is_file():
            y = load_yaml(d / f"{file}.yaml")
            out[name] = {"wav": str((d / f"{file}.wav").resolve()), "text": y["text"], "describe": y.get("describe", ""),
                         **({"prints": str((d / f"{file}.npz").resolve())} if (d / f"{file}.npz").is_file() else {}),
                         **({"lowpass": spk[name]["lowpass"]} if (spk.get(name) or {}).get("lowpass") else {})}
    return out


def missing(beats: list[dict], voice: dict) -> list[str]:
    """What has to be done before this storyboard can be voiced: heroes who speak and have no voice."""
    who = {voice.get("narrator", "narrator")} | {b.get("speaker") for b in beats} | {s.get("speaker") for b in beats for s in b.get("says") or []}
    have = voices(voice)
    return [f"нет голоса «{w}»: нужны assets/voices/{w}.wav (образец 5–12 с) и {w}.yaml (text, describe)" for w in sorted(who - {None}) if w not in have]


def job_of(beats: list[dict], out_dir: Path, voice: dict) -> Path:
    job = {"home": str(python_of(voice).parent.parent.parent), "narrator": voice.get("narrator", "narrator"), "voices": voices(voice),
           "gap": voice.get("gap_sec", voice.get("beat_gap_sec", 0.32)), "level_db": voice.get("level_db"), "takes": voice.get("takes", 4),
           "rounds": voice.get("rounds", 3), "batch": voice.get("batch", 8), "seed": voice.get("seed", 1), "speed": voice.get("speed", 1.0),
           "stress_check": voice.get("stress_check", True), "turn_gap": 0.28, "pauses": voice.get("pauses") or {},
           "beats": [{"text": spoken_of(b), "speed": b.get("voice_speed", 1.0), "pause_after": b.get("pause_after", 0.0), "group": b.get("voice_group"),
                      "pause_before": b.get("voice_pause_before"), "speaker": b.get("speaker"), "says": b.get("says"), "level": b.get("voice_level"),
                      "direct": b.get("voice_direct"), **({"stress": b["voice_stress"]} if b.get("voice_stress") else {})} for b in beats],
           "out_wav": str((out_dir / "voice.wav").resolve()), "out_json": str((out_dir / "voice_words.json").resolve())}
    (out_dir / "voice_job.json").write_text(json.dumps(job, ensure_ascii=False, indent=1), encoding="utf-8")
    return out_dir / "voice_job.json"


def command(voice: dict, *args: str) -> list[str]:
    return [str(python_of(voice)), str(ROOT / "factory" / "qwen_say.py"), *args]


def spoken(jobs: list[Path], voice: dict):
    """(job, {ok, log}) of every job as soon as it is voiced. The models stay on the card between the jobs and between the calls."""
    tickets = {gpu_queue.submit(j): j for j in jobs}
    for t, res in gpu_queue.results(list(tickets), command(voice, "--serve")):
        yield tickets[t], res


def design(yamls: list[Path], out: Path, put: Path, voice: dict, takes: int = 3, pick: list[str] = ()) -> int:
    """`factory new-voice`: see qwen_design.py."""
    cmd = [str(python_of(voice)), "-X", "utf8", str(ROOT / "factory" / "qwen_design.py"), *(str(Path(y).resolve()) for y in yamls)]
    return subprocess.run([*cmd, "--home", str(python_of(voice).parent.parent.parent), "--out", str(Path(out).resolve()), "--put", str(Path(put).resolve()),
                           "--takes", str(takes), "--pick", *pick], cwd=ROOT).returncode


def synthesize(beats: list[dict], out_dir: Path, voice: dict) -> dict:
    if not available(voice):
        raise RuntimeError(f"Qwen voice: no engine in {python_of(voice).parent.parent.parent} (venv, VoiceDesign, Base; `voice.draft.home`)")
    out_dir = Path(out_dir)
    job = job_of(beats, out_dir, voice)
    (_, res), = spoken([job], voice)
    (out_dir / "voice_log.txt").write_text(res["log"], encoding="utf-8")
    if not res["ok"]:
        raise RuntimeError(f"Qwen voice failed: {res['log'].strip()[-600:]}")
    return timeline_of(beats, json.loads((out_dir / "voice_words.json").read_text(encoding="utf-8")), "qwen")
