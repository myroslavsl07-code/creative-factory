"""`python -m factory.fastcopy F:/factory-models`: the models of the voice and of the recognition on a fast disk, the originals stay.

Copies hf (Whisper), ruaccent, espeech, vocos from VC_MODELS_DIR, compares every file with its original and only then writes `<name>.ok`:
espeech_tts.model_dir() reads a copy that has it. Set the folder in config.yaml, `voice.fast_models_dir`.
"""
from __future__ import annotations

import hashlib
import shutil
import sys
from pathlib import Path

from .local_voice import models_dir

NAMES = ("hf", "ruaccent", "espeech", "vocos")


def _sum(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 22):
            h.update(b)
    return h.hexdigest()


def copy(src: Path, dst: Path, names=NAMES, spare: float = 10e9) -> list[str]:
    """The names that are ready in `dst`. Raises when the disk would be left with less than `spare` bytes."""
    todo = [n for n in names if (src / n).is_dir() and not (dst / f"{n}.ok").is_file()]
    files = {n: [p.relative_to(src) for p in (src / n).rglob("*") if p.is_file()] for n in todo}
    need = sum((src / p).stat().st_size for q in files.values() for p in q if not (dst / p).is_file())
    dst.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(dst).free - need < spare:
        raise SystemExit(f"{dst}: {need / 1e9:.1f} GB to copy, {shutil.disk_usage(dst).free / 1e9:.1f} GB free")
    for n in todo:
        for p in files[n]:
            (dst / p).parent.mkdir(parents=True, exist_ok=True)
            if not (dst / p).is_file() or (dst / p).stat().st_size != (src / p).stat().st_size:
                shutil.copy2(src / p, dst / p)
            if _sum(src / p) != _sum(dst / p):
                raise SystemExit(f"{dst / p} differs from its original")
        (dst / f"{n}.ok").write_text(f"{len(files[n])} files\n", encoding="utf-8")
        print(f"{n}: {len(files[n])} files are the same", flush=True)
    return [n for n in names if (dst / f"{n}.ok").is_file()]


if __name__ == "__main__":
    copy(models_dir(), Path(sys.argv[1]))
