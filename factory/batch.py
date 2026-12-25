"""Many episodes in one go: `python -m factory batch EP.yaml EP.yaml ... [--draft]`.

The graphics card and the processor work at the same time: one process voices all the episodes one after another
(the models load once and stay for the next call, see gpu_queue.py), and an episode is drawn as soon as its voice is ready. While one episode is encoded and
checked, the next one is already drawn (render.SCENE_LOCK). Voices go through the take cache, so the picture of every
episode is exactly the one `make` gives.
"""
from __future__ import annotations

import os
import subprocess
import threading
import time
from pathlib import Path

from . import espeech_voice, pipeline, qwen_voice, storyboard
from .common import ROOT, read_json


def run(paths: list[Path], draft: bool = True, at_once: int = 2) -> dict[str, dict]:
    t0 = time.monotonic()
    runs = [storyboard.plan(p, draft=draft) for p in paths]
    ready = {r: threading.Event() for r in runs}
    jobs: dict[str, Path] = {}
    cmd: list[str] = []
    acted: dict[Path, tuple[Path, dict]] = {}                 # the jobs of the voices that act: they go through the queue of the card
    for r in runs:
        for v in read_json(r / "plan.json")["variants"]:
            voice = v.get("voice") or {}
            if voice.get("_project_dir") and voice.get("engine") == "qwen" and qwen_voice.available(voice):
                d = r / v["id"] / "_voice"
                d.mkdir(parents=True, exist_ok=True)
                acted[qwen_voice.job_of(v["beats"], d, voice)] = (r, voice)
            elif voice.get("_project_dir") and voice.get("ref") and espeech_voice.available():
                d = r / v["id"] / "_voice"
                d.mkdir(parents=True, exist_ok=True)
                jobs[str(espeech_voice.job_of(v["beats"], d, voice).resolve())] = r
                cmd = [str(espeech_voice.VENV_PY), str(ROOT / "factory" / "espeech_tts.py"), "--jobs"]
    voiced: dict[str, float] = {}

    def voices() -> None:
        try:
            if acted:
                for j, res in qwen_voice.spoken(list(acted), next(iter(acted.values()))[1]):
                    (j.parent / "voice_log.txt").write_text(res["log"], encoding="utf-8")
                    if res["ok"]:
                        r = acted[j][0]
                        voiced[r.name] = round(time.monotonic() - t0, 1)
                        ready[r].set()
            if jobs:
                p = subprocess.Popen([*cmd, *jobs],
                                     stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8", errors="replace",
                                     cwd=ROOT, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
                for line in p.stdout:
                    if line.startswith("JOB DONE "):
                        r = jobs.get(line[9:].strip())
                        if r:
                            voiced[r.name] = round(time.monotonic() - t0, 1)
                            ready[r].set()
                p.wait()
        finally:                                             # a failed voice is made (and reported) by the episode itself
            for e in ready.values():
                e.set()

    results: dict[str, dict] = {}
    slots = threading.Semaphore(at_once)

    def one(r: Path) -> None:
        ready[r].wait()
        with slots:
            try:
                results[r.name] = pipeline.render_run(r)
            except Exception as e:      # noqa: BLE001 - one broken episode must not stop the others
                results[r.name] = {"v01": {"error": f"{type(e).__name__}: {e}"}}
        ok = all((x.get("qa") or {}).get("ok") for x in results[r.name].values())
        print(f"EPISODE {r.name}: {'ok' if ok else 'LOOK AT THE REPORT'}, voice ready at {voiced.get(r.name, 0)} s, "
              f"video at {time.monotonic() - t0:.0f} s", flush=True)

    threading.Thread(target=voices, daemon=True).start()
    pool = [threading.Thread(target=one, args=(r,)) for r in runs]
    for t in pool:
        t.start()
    for t in pool:
        t.join()
    sec = time.monotonic() - t0
    print(f"BATCH: {len(runs)} episodes in {sec:.0f} s, {sec / max(len(runs), 1):.0f} s each", flush=True)
    return results
