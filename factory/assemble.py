"""`factory assemble EP`: the «Assemble» step of an episode done by code.

Every drawer leaves one small file, `EP/patches/<template>.yaml`:

    template: wb29
    scenes:
      4: {params: {mode: fly, planeX: 100}, sheet_t: 2.4}      # scene numbers as on the sheet (or a scene's `id`)
      5: {params: {mode: scoop, dustT: 0.7, oldKey: null}}     # null removes a key
    notes: "planeX 100 keeps the whole plane in the frame"

`assemble` merges the patches into `EP/storyboard.yaml` (comments and key order of the file stay,
factory/yaml_patch.py), moves the applied ones to `EP/patches/applied/`, rebuilds the project's
`scenes/PARAMS.md` from the header comment of every template, makes the earshot sounds the storyboard
names and the project does not have yet, then runs lint, check and the full sheet and prints a short report.
"""
from __future__ import annotations

import datetime as dt
import re
from pathlib import Path

import yaml

from . import project, storyboard, yaml_patch

MARKER = "<!-- factory assemble: everything below this line is rebuilt from the header comment of every scenes/*.html; write above it -->"
SCENE_KEYS = ("params", "template")          # keys of a scene patch that live under the scene's `visual`


# --- patches ----------------------------------------------------------------------------------

def _index(scenes: list[dict], key) -> int:
    """A scene of the storyboard by its number (1-based, as on the sheet) or by its `id`."""
    if isinstance(key, int) or (isinstance(key, str) and key.strip().isdigit()):
        n = int(key)
        if not 1 <= n <= len(scenes):
            raise ValueError(f"scene {n}: the storyboard has {len(scenes)} scenes")
        return n - 1
    for i, sc in enumerate(scenes):
        if str(sc.get("id", "")) == str(key):
            return i
    raise ValueError(f"scene {key!r}: no scene with this number or id")


def storyboard_patch(sb: dict, patch: dict) -> dict:
    """One drawer's patch as a patch of the storyboard file: `params` and `template` of a scene go under
    its `visual`, every other key is the scene's own (sheet_t, sfx, cuts, place, ...)."""
    scenes = sb.get("scenes") or []
    if not isinstance(patch, dict) or not isinstance(patch.get("scenes"), dict):
        raise ValueError("a patch needs `scenes: {<scene number>: {...}}`")
    out: dict[int, dict] = {}
    for key, change in patch["scenes"].items():
        i = _index(scenes, key)
        if not isinstance(change, dict):
            raise ValueError(f"scene {key}: the change must be a mapping of keys")
        visual = dict(change.get("visual") or {})
        visual.update({k: change[k] for k in SCENE_KEYS if k in change})
        have = (scenes[i].get("visual") or {}).get("template")
        want = visual.get("template") or patch.get("template")
        if "params" in visual and want and have != want:
            if "template" not in visual and have:
                raise ValueError(f"scene {key} uses template «{have}», the patch is for «{want}»: put `template: {want}` "
                                 f"into the scene's change to switch it")
            visual["template"] = want
        item = {k: v for k, v in change.items() if k not in (*SCENE_KEYS, "visual")}
        if visual:
            item["visual"] = visual
        out[i] = item
    return {"scenes": out}


def merge_patches(ep: Path) -> dict:
    """Merge every EP/patches/*.yaml into EP/storyboard.yaml. Returns {merged: [(file, scenes, notes)],
    failed: [(file, why)]}; a patch that cannot be applied stays where it is and the others still go in."""
    path = ep / "storyboard.yaml"
    files = sorted((ep / "patches").glob("*.yaml")) + sorted((ep / "patches").glob("*.yml")) if (ep / "patches").is_dir() else []
    res: dict = {"merged": [], "failed": []}
    for f in files:
        with open(path, encoding="utf-8-sig", newline="") as fh:      # newline="": the file's line breaks stay
            text = fh.read()
        try:
            patch = yaml.safe_load(f.read_text(encoding="utf-8-sig"))
            new = yaml_patch.merge(text, storyboard_patch(yaml.safe_load(text), patch))
        except (ValueError, yaml.YAMLError) as e:
            res["failed"].append((f.name, str(e).splitlines()[0]))
            continue
        with open(path, "w", encoding="utf-8", newline="") as fh:
            fh.write(new)
        done = ep / "patches" / "applied"
        done.mkdir(exist_ok=True)
        to = done / f.name
        if to.exists():                               # a later round of the same template
            to = done / f"{f.stem}_{dt.datetime.now():%Y%m%d_%H%M%S}{f.suffix}"
        f.replace(to)
        res["merged"].append((f.name, sorted(_index(yaml.safe_load(text)["scenes"], k) + 1 for k in patch["scenes"]),
                              str(patch.get("notes") or "").strip()))
    return res


# --- scenes/PARAMS.md -------------------------------------------------------------------------

def header(html: str) -> str:
    """The leading comment block of a template, verbatim: the `//` lines (or the `/* */` block) that open its
    first own <script>, or an HTML comment before it."""
    body = re.sub(r"<!--(BASE|INCLUDE:[\w.-]+)-->", "", html)
    m = re.search(r"<script[^>]*>\s*\n?", body)
    head = body[:m.start()] if m else body
    note = re.search(r"<!--(.*?)-->", head, re.S)
    if note and note.group(1).strip():
        return note.group(1).strip()
    if not m:
        return ""
    rest = body[m.end():]
    block = re.match(r"\s*/\*(.*?)\*/", rest, re.S)
    if block:
        return block.group(1).strip()
    lines = []
    for ln in rest.splitlines():
        if ln.strip().startswith("//"):
            lines.append(ln.rstrip())
        elif ln.strip() or lines:
            break
    return "\n".join(lines)


def rebuild_params(pdir: Path) -> Path | None:
    """PROJECT/scenes/PARAMS.md: what was written by hand stays above the marker line, below it one section
    per template with its header comment. A file without the marker is all hand-written: it is kept whole."""
    sdir = Path(pdir) / "scenes"
    if not sdir.is_dir():
        return None
    out = sdir / "PARAMS.md"
    old = ""
    if out.exists():
        with open(out, encoding="utf-8-sig", newline="") as fh:        # newline="": the hand-written part stays byte for byte
            old = fh.read()
    nl = "\r\n" if "\r\n" in old else "\n"
    preface = old.split(MARKER)[0].rstrip() if old else "# Scene params"
    # The reference every agent reads stays small: below the marker only an index, one line per template.
    # The whole header of each template goes to PARAMS_full.md, where an agent reads the one section it needs.
    rows = [MARKER, "", "Index of the templates (the first line of each header). The full header of one template: the",
            "`## <template>` section of `PARAMS_full.md` in this folder — read that one section, not the file.", ""]
    full = ["# Scene params, full: the header comment of every template (rebuilt by `factory assemble`)", ""]
    for f in sorted(sdir.glob("*.html")):
        head = header(f.read_text(encoding="utf-8-sig"))
        first = next((ln.strip(" /*-") for ln in head.splitlines() if ln.strip(" /*-")), "") if head else ""
        rows.append(f"- `{f.stem}`: {first[:160]}" if first else f"- `{f.stem}`")
        full += [f"## {f.stem}", "", "```js", head, "```", ""] if head else [f"## {f.stem}", "", "(no header comment in the template)", ""]
    with open(sdir / "PARAMS_full.md", "w", encoding="utf-8", newline="") as fh:
        fh.write(nl.join("\n".join(full).split("\n")))
    text = preface + nl + nl + nl.join("\n".join(rows).split("\n"))
    if text != old:
        with open(out, "w", encoding="utf-8", newline="") as fh:
            fh.write(text)
    return out


# --- sounds -----------------------------------------------------------------------------------

def make_sounds(pdir: Path, sb: dict) -> list[str]:
    """Render the earshot sounds the storyboard names and the project does not have yet; one report line per
    new sound with how it is heard. An Openverse sound is never downloaded here: it is only named."""
    from . import sfx
    rows, seen = [], set()
    for i, sc in enumerate(sb.get("scenes") or []):
        for cue in sc.get("sfx") or []:
            cue = {"sound": cue} if isinstance(cue, str) else cue
            sound, source = str((cue or {}).get("sound") or "").strip(), (cue or {}).get("source", "earshot")
            if not sound or (source, sound) in seen:
                continue
            seen.add((source, sound))
            if sfx.cached(pdir, sound, source):
                continue
            if source != "earshot":
                rows.append(f"  ! scene {i + 1}: «{sound}» ({source}) is not in the project: "
                            f"`factory sfx PROJECT \"{sound}\" --source {source}` (assemble downloads nothing)")
                continue
            try:
                f = sfx.make_earshot(pdir, sound)
                rows.append(f"  scene {i + 1}: made {f.name}; heard: {sfx.fit_line(f, sound)}")
            except Exception as e:      # noqa: BLE001 — a sound that fails must not stop the picture checks
                rows.append(f"  ! scene {i + 1}: «{sound}» was not made: {str(e).splitlines()[0][:200]}")
    return rows


# --- the step ---------------------------------------------------------------------------------

def main(episode: Path | str, mode: str = "all") -> int:
    from . import check, sheets
    ep = Path(episode)
    ep = ep.parent if ep.is_file() else ep
    path = ep / "storyboard.yaml"
    if not path.exists():
        print(f"assemble: no {path}")
        return 1
    pdir = project.for_path(path)
    bad = False

    got = merge_patches(ep)
    for name, scenes, notes in got["merged"]:
        print(f"merged: {name} → scenes {', '.join(map(str, scenes))}" + (f" — {notes}" if notes else ""))
    for name, why in got["failed"]:
        print(f"  ✗ patch {name} NOT merged (left in patches/): {why}")
        bad = True
    if not got["merged"] and not got["failed"]:
        print("merged: no patches in patches/")

    if pdir:
        out = rebuild_params(pdir)
        if out:
            print(f"params: {out} ({len(list((pdir / 'scenes').glob('*.html')))} templates)")
    try:
        sb = storyboard.load(path)
    except ValueError as e:
        print(f"  ✗ storyboard: {e}")
        print("assemble: FAILED")
        return 1
    if pdir:
        rows = make_sounds(pdir, sb)
        print(f"sounds: {len([r for r in rows if not r.startswith('  !')])} made" + ("" if rows else " (every sound is in the project)"))
        print("\n".join(rows), end="\n" if rows else "")

    res = storyboard.lint(storyboard.to_variant(sb), sb)
    for warning in res.get("warnings", []):
        print(f"  ! {warning}")
    for issue in res["issues"]:
        print(f"  ✗ {issue}")
    print(f"lint: {'ok' if res['ok'] else 'FAILED'} ({len(sb['scenes'])} scenes, ~{res['est_duration_sec']:.0f} s, "
          f"{len(res['issues'])} errors, {len(res.get('warnings', []))} warnings)")
    bad |= not res["ok"]

    chk = check.run(path, mode=mode, lint=False)          # lint's own findings are printed above
    for f in chk["findings"]:
        print(check.line(f))
    print(check.summary(chk) + f" → {chk['md']}")
    bad |= not chk["ok"]

    for page in sheets.pages(sheets.storyboard_sheet(path)):
        print(f"sheet: {page}")
    print("assemble: FAILED" if bad else "assemble: ok")
    return 1 if bad else 0
