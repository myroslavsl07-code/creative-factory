"""The project's cast: who is who, what they wear from which chapter, where things happen. One file per project,
`PROJECT/cast.yaml`, read by code (episode sources, lint, sprites) and edited by people and agents.

    python -m factory cast scan PROJECT [--chapters 1-50] [--min 4]   # name candidates from the book → novel/cast_candidates.md
    python -m factory cast who PROJECT --chapter 12 [--text FILE]      # who and where in a chapter / a text, with outfits
    python -m factory cast check EP/storyboard.yaml                    # speakers and actors of a storyboard are in the cast
    python -m factory cast sprites PROJECT [--id liyao] [--no-bake]    # generated pixel sprites → assets/cast, scenes/_cast.js

cast.yaml:

    defaults: {height: 120}            # sprite height in the project's logical pixels
    characters:
      liyao:
        name: Ли Яо                    # how the video says it
        source_names: [Li Yao]         # how the book writes it (any language)
        aliases: [Стервятник, Vulture] # nicknames, titles
        role: hero                     # hero | main | side | extra
        first_chapter: 1
        about: 17-year-old salvager, quick, cocky, kind underneath
        sprite: generated              # generated (factory cast sprites) | rig (drawn by the project's own code) | pack
        look: {build: lean, hair: {style: spiky, color: night}, eyes: ink, skin: skin}
        outfits:                       # clothes change ONLY when the story changes them; the newest one up to the chapter wins
          - {from_chapter: 1, name: salvager, about: dusty steel-white windbreaker, goggles on the forehead,
             look: {top: {style: jacket, color: coat}, bottom: {style: pants, color: dusk}, shoes: {style: boots}, extras: [goggles]}}
        voice: {speaker: liyao}
    locations:
      graveyard: {name: Кладбище артефактов, source_names: [Artifact Graveyard], first_chapter: 1,
                  about: ..., scene: graveyard}   # scene = the project's template that draws it: drawn once, reused
    props:
      small_black: {name: Малыш Чёрный, source_names: [Small Black], about: ...}

Colours in `look` are hex or a key of the theme's `scene` colours (theme.yaml), so the cast follows the palette.
"""
from __future__ import annotations

import copy
import re
from collections import Counter
from pathlib import Path

import yaml

from .common import load_yaml

KINDS = ("characters", "locations", "props")
STOP = set("""the a an and but or if then when while he she it they we you i his her its their our your my me him them
this that these those there here what why how who whom which yes no not oh ah well so as at by for from in into of on
to with without after before again all any some each every one two three first last mr mrs miss sir lady lord master
chapter volume part ok okay hey hmm huh however although because since until unless though even still just only also
now later today tomorrow yesterday he's she's it's i'm don't can't won't didn't wasn't isn't aren't what's that's
он она оно они мы вы ты я его её ее их нас вас меня тебя ему ей им нам вам мне тебе это этот эта эти тот та те то
что как когда где куда зачем почему кто чей который но и а или да нет не ни же ли бы вот вон уже ещё еще тоже также
так там тут здесь потом теперь сейчас всё все весь вся глава часть том господин госпожа мастер учитель брат сестра
ох ах эх ну ладно хорошо однако хотя если пока может можно нужно надо даже только лишь просто""".split())


def path(pdir: Path) -> Path:
    return Path(pdir) / "cast.yaml"


def load(pdir: Path) -> dict:
    f = path(pdir)
    data = (load_yaml(f) or {}) if f.exists() else {}
    for k in KINDS:
        data[k] = data.get(k) or {}
    data["defaults"] = data.get("defaults") or {}
    return data


def names_of(entry: dict, ident: str = "") -> list[str]:
    out = [entry.get("name") or "", *(entry.get("source_names") or []), *(entry.get("aliases") or []), ident]
    return [n for n in dict.fromkeys(str(x).strip() for x in out) if len(n) >= 2]


def _pattern(names: list[str]) -> re.Pattern | None:
    names = sorted({n for n in names if len(n) >= 3 or not n.isascii()}, key=len, reverse=True)
    if not names:
        return None
    # Russian names decline (Ли Яо / Ли Яо; Лян → Ляна, Ляну): a Cyrillic name of 4+ letters also matches its endings
    alts = [re.escape(n) + (r"\w{0,3}" if re.search(r"[а-яё]$", n, re.I) and len(n) >= 4 else "") for n in names]
    return re.compile(r"(?<![\w])(?:" + "|".join(alts) + r")(?![\w])", re.I)


def deep_merge(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    for k, v in (b or {}).items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


def outfit_at(char: dict, chapter: int | None) -> tuple[int, dict]:
    """(index, outfit) worn at `chapter`: the newest outfit with from_chapter ≤ chapter (no outfits: index -1)."""
    outs = char.get("outfits") or []
    if not outs:
        return -1, {}
    ch = chapter if chapter is not None else 10 ** 9
    best = 0
    for i, o in enumerate(outs):
        if int(o.get("from_chapter") or 0) <= ch:
            best = i
    return best, outs[best]


def look_at(char: dict, chapter: int | None, defaults: dict | None = None) -> dict:
    _, o = outfit_at(char, chapter)
    return deep_merge(deep_merge({"height": (defaults or {}).get("height", 120)}, char.get("look") or {}), o.get("look") or {})


def who(cast: dict, text: str, chapter: int | None = None) -> dict:
    """{kind: [(id, entry, mentions)]} of every cast entry named in `text`, most mentioned first."""
    out = {}
    for kind in KINDS:
        found = []
        for ident, e in cast[kind].items():
            pat = _pattern(names_of(e or {}, ident))
            n = len(pat.findall(text)) if pat else 0
            if n:
                found.append((ident, e or {}, n))
        out[kind] = sorted(found, key=lambda x: -x[2])
    out["chapter"] = chapter
    return out


def who_md(w: dict) -> list[str]:
    ch = w.get("chapter")
    lines = ["## In this episode (cast.yaml)"]
    if not any(w[k] for k in KINDS):
        return lines + ["- nobody from cast.yaml is named here: run `cast scan` and add the characters"]
    for ident, e, n in w["characters"]:
        k, o = outfit_at(e, ch)
        wear = f"; wears «{o.get('name', k + 1)}»: {o.get('about', '')}" if o else ""
        spr = e.get("sprite", "generated")
        lines.append(f"- **{e.get('name', ident)}** (`{ident}`, {e.get('role', 'side')}, ×{n}): {e.get('about', '')}{wear} [sprite: {spr}]")
    for kind, title in (("locations", "Places"), ("props", "Things")):
        if w[kind]:
            lines.append(f"- {title}: " + "; ".join(
                f"{e.get('name', i)} (`{i}`{', scene ' + e['scene'] if e.get('scene') else ', no scene yet'})" for i, e, _ in w[kind]))
    return lines


def known_names(cast: dict) -> set[str]:
    return {n.lower() for k in KINDS for i, e in cast[k].items() for n in names_of(e or {}, i)}


def scan(pdir: Path, first: int | None = None, last: int | None = None, min_count: int = 4, top: int = 80) -> Path:
    """Name candidates by counting: capitalised words (and runs of them) that are not at the start of a sentence,
    seen at least `min_count` times. Nothing is added to cast.yaml: a person or an agent decides."""
    from . import novel
    cast = load(pdir)
    known = known_names(cast)
    b = novel.book(pdir)
    chapters = [c["n"] for c in b["chapters"] if (first is None or c["n"] >= first) and (last is None or c["n"] <= last)]
    count, first_seen, sample = Counter(), {}, {}
    cap = r"[A-ZА-ЯЁІЇЄҐ][\w'’\-]*"
    run = re.compile(rf"(?<![\w])({cap}(?:\s+{cap}){{0,2}})")
    for n in chapters:
        _, paras = novel.chapter_paras(pdir, n)
        for p in paras:
            for sent in re.split(r"(?<=[.!?…])\s+|[—–]\s+|[«\"“]", p):
                sent = sent.strip()
                for m in run.finditer(sent):
                    name = m.group(1)
                    words = name.split()
                    if m.start() == 0 and len(words) == 1:   # one capitalised word at a sentence start says nothing
                        continue
                    while words and words[0].lower() in STOP:
                        words = words[1:]
                    while words and words[-1].lower() in STOP:
                        words = words[:-1]
                    if not words or all(w.lower() in STOP for w in words) or len(name) < 2:
                        continue
                    name = " ".join(words)
                    if name.lower() in known or name.isupper() and len(name) > 4:
                        continue
                    count[name] += 1
                    first_seen.setdefault(name, n)
                    sample.setdefault(name, p[:160])
    # a single word that is always part of a longer name is that name
    for name in list(count):
        if " " not in name:
            longer = sum(c for k, c in count.items() if k != name and name in k.split())
            if longer >= count[name] * 0.8:
                del count[name]
    rows = [(k, c) for k, c in count.most_common() if c >= min_count][:top]
    out = novel.ndir(pdir) / "cast_candidates.md"
    lines = [f"# Name candidates, chapters {chapters[0] if chapters else '—'}–{chapters[-1] if chapters else '—'}",
             "", "Counted by code: capitalised words that are not at a sentence start. Add the real ones to cast.yaml "
             "(characters / locations / props) with source_names; names already in cast.yaml are not listed.", "",
             "| name | times | first chapter | context |", "|---|---|---|---|"]
    for k, c in rows:
        lines.append(f"| {k} | {c} | {first_seen[k]} | {sample[k].replace('|', '/')} |")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return out


def _actors(obj):
    """Every `who` / `actor` value anywhere in a scene's params (the cast of a depth layer, a duo, a bust)."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("who", "actor", "actors") and isinstance(v, (str, list)):
                yield from ([v] if isinstance(v, str) else [x for x in v if isinstance(x, str)])
            else:
                yield from _actors(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _actors(v)


def check(storyboard: Path) -> list[str]:
    """Issues: a speaker or an actor of the storyboard that cast.yaml does not know, a generated character whose
    sprite sheet for the episode's outfit is not made yet."""
    from . import project
    sb = load_yaml(storyboard) or {}
    pdir = project.for_path(storyboard)
    if not pdir or not path(pdir).exists():
        return []
    cast = load(pdir)
    ids = {i: e or {} for i, e in cast["characters"].items()}
    by_name = {n.lower(): i for i, e in ids.items() for n in names_of(e, i)}
    chapter = sb.get("chapter")
    if chapter is None and isinstance(sb.get("source"), dict):
        chapter = sb["source"].get("chapter")
    issues, used = [], set()
    for k, beat in enumerate(sb.get("scenes") or sb.get("beats") or [], 1):
        names = [beat.get("speaker")] + [s.get("speaker") for s in beat.get("says") or []]
        names += list(_actors((beat.get("visual") or {}).get("params") or beat.get("params") or {}))
        for n in names:
            if not n or not isinstance(n, str) or n.lower() in ("narrator", "рассказчик"):
                continue
            ident = n if n in ids else by_name.get(n.lower())
            if not ident:
                issues.append(f"scene {k}: «{n}» is not in cast.yaml (add it, or use its id)")
            else:
                used.add(ident)
    for ident in sorted(used):
        e = ids[ident]
        if e.get("sprite", "generated") != "generated":
            continue
        idx, _ = outfit_at(e, chapter)
        sheet = Path(pdir) / "assets" / "cast" / ident / f"outfit{max(idx, 0)}.png"
        if not sheet.exists():
            issues.append(f"{ident}: no sprite sheet for its outfit {max(idx, 0)} yet: `factory cast sprites {Path(pdir).name} --id {ident}`")
    return issues


def bible_names(pdir: Path) -> dict[str, list[str]]:
    """For bible_check: {NAME AS IN THE BIBLE: [names in params]} from cast.yaml (empty without one)."""
    cast = load(pdir)
    return {str((e or {}).get("name", i)).upper(): [n.lower() for n in names_of(e or {}, i)]
            for i, e in cast["characters"].items()}


def dump(pdir: Path, cast: dict) -> Path:
    f = path(pdir)
    f.write_text(yaml.safe_dump(cast, allow_unicode=True, sort_keys=False, width=120), encoding="utf-8")
    return f


# --- sprites -----------------------------------------------------------------------------------------------------

JS = r"""
// castActor(g, id, anim, t, x, gy, o): a cast member drawn from its generated sheet. anim: idle | talk | walk | point | shout.
// (x, gy) = the point between the feet on the scene's grid. o.chapter picks the outfit (default PARAMS.chapter, else the
// newest), o.scale (1 = the cast height in grid pixels), o.dir -1 or o.flip mirrors, o.fps, o.frame fixes a frame.
function castOutfit(id, chapter) {
  const c = window.CAST[id]; if (!c) return null;
  const ch = chapter != null ? chapter : (window.PARAMS && PARAMS.chapter != null ? PARAMS.chapter : 1e9);
  let best = c.outfits[0];
  for (const of of c.outfits) if (of.from <= ch) best = of;
  return best;
}
function castActor(g, id, anim, t, x, gy, o = {}) {
  const c = window.CAST && window.CAST[id];
  if (!c) { (window.RIG_ERRORS = window.RIG_ERRORS || []).push("cast: no sheet for " + id); return null; }
  const of = castOutfit(id, o.chapter), im = document.getElementById(of.img);
  const [cw, chh] = c.cell, r = c.rows[anim] || c.rows.idle, n = r[1];
  const fps = o.fps || ({ walk: 8, talk: 6, shout: 4, point: 2 }[anim] || 2);
  const k = o.frame != null ? Math.min(o.frame, n - 1) : Math.floor((t || 0) * fps + 1e-6) % n;
  const s = o.scale || 1, flip = o.flip || o.dir === -1;
  const dx = Math.round(x - (cw / 2) * s), dy = Math.round(gy - c.foot * s);
  g.save(); g.imageSmoothingEnabled = false;
  if (flip) { g.translate(dx + cw * s, dy); g.scale(-1, 1); g.drawImage(im, k * cw, r[0] * chh, cw, chh, 0, 0, cw * s, chh * s); }
  else g.drawImage(im, k * cw, r[0] * chh, cw, chh, dx, dy, cw * s, chh * s);
  g.restore();
  return { head: [x, gy - c.height * s], cell: [cw * s, chh * s] };
}
// castProp(g, id, x, y, o): a generated prop (sword, talisman, bottle, crystal, cube, book) centred on (x, y).
// o.ang (radians, 0 = tip to the right), o.scale, o.flip, o.alpha, o.t (glowing things pulse), o.frame.
function castProp(g, id, x, y, o = {}) {
  const c = window.CAST_PROPS && window.CAST_PROPS[id];
  if (!c) { (window.RIG_ERRORS = window.RIG_ERRORS || []).push("cast: no prop " + id); return; }
  const im = document.getElementById(c.img), [w, h] = c.cell, s = o.scale || 1;
  const k = o.frame != null ? o.frame : Math.floor((o.t || 0) * 4 + 1e-6) % c.frames;
  g.save(); g.imageSmoothingEnabled = false; if (o.alpha != null) g.globalAlpha = o.alpha;
  g.translate(Math.round(x), Math.round(y)); if (o.ang) g.rotate(o.ang); if (o.flip) g.scale(-1, 1);
  g.drawImage(im, k * w, 0, w, h, Math.round(-w * s / 2), Math.round(-h * s / 2), w * s, h * s);
  g.restore();
}
"""


def sprites(pdir: Path, only: str | None = None, bake: bool = True) -> dict:
    """Every outfit of every `sprite: generated` character → assets/cast/<id>/outfit<k>.png, a contact sheet
    assets/cast/_preview.png to approve, and scenes/_cast.js (the sheets as data URIs + castActor)."""
    import base64
    import io
    import json
    from . import pixelchar as pc
    from .common import load_yaml as _ly
    pdir = Path(pdir)
    cast = load(pdir)
    theme_f = pdir / "theme.yaml"
    scene = (_ly(theme_f) or {}).get("scene") if theme_f.exists() else {}
    pal = pc.Palette(scene)
    out_dir = pdir / "assets" / "cast"
    made, items, meta, imgs = [], [], {}, []
    for ident, e in cast["characters"].items():
        e = e or {}
        if e.get("sprite", "generated") != "generated":
            continue
        outs = e.get("outfits") or [{"from_chapter": e.get("first_chapter", 1)}]
        meta[ident] = {"name": e.get("name", ident), "outfits": []}
        for k, o in enumerate(outs):
            look = deep_merge(deep_merge({"height": cast["defaults"].get("height", 120)}, e.get("look") or {}), o.get("look") or {})
            f = out_dir / ident / f"outfit{k}.png"
            if only in (None, ident) or not f.exists():
                sh = pc.sheet(look, pal, f"{ident}:{k}")
                pc.save(sh, f)
                made.append(str(f.relative_to(pdir)))
            else:
                from PIL import Image
                sh = Image.open(f).convert("RGBA")
            items.append((f"{ident} / outfit {k} (from ch. {o.get('from_chapter', 1)})", sh, look))
            W, Hc, foot = pc.cell_size(look)
            meta[ident].update(cell=[W, Hc], foot=foot, height=int(look.get("height", 120)), rows=pc.ROWS)
            img_id = f"cast-{ident}-{k}"
            meta[ident]["outfits"].append({"from": int(o.get("from_chapter") or 0), "img": img_id})
            if bake:
                buf = io.BytesIO()
                sh.save(buf, "PNG", optimize=True)
                imgs.append((img_id, base64.b64encode(buf.getvalue()).decode("ascii")))
    props_meta = {}
    for ident, e in cast["props"].items():
        look = (e or {}).get("look") or {}
        if not look.get("kind"):
            continue
        f = out_dir / "_props" / f"{ident}.png"
        if only in (None, ident) or not f.exists():
            sh = pc.prop_sheet(look, pal, ident)
            pc.save(sh, f)
            made.append(str(f.relative_to(pdir)))
        else:
            from PIL import Image
            sh = Image.open(f).convert("RGBA")
        W, H = pc.prop_size(look)
        props_meta[ident] = {"cell": [W, H], "frames": pc.PROP_FRAMES, "img": f"prop-{ident}"}
        items.append((f"prop {ident} ({look['kind']})", sh, {"_prop": True}))
        if bake:
            buf = io.BytesIO()
            sh.save(buf, "PNG", optimize=True)
            imgs.append((f"prop-{ident}", base64.b64encode(buf.getvalue()).decode("ascii")))
    if items:
        bg = pal.ramp(scene.get("night", "#252b3b"))[1] if scene else (37, 43, 59)
        pc.preview(items, bg).save(out_dir / "_preview.png")
    js = None
    if bake and (meta or props_meta):
        lines = ["// Baked by `python -m factory cast sprites` from cast.yaml: do not edit by hand."]
        lines += [f'document.write(\'<img id="{i}" style="display:none" src="data:image/png;base64,{b}">\');' for i, b in imgs]
        lines.append(f"window.CAST = {json.dumps(meta, ensure_ascii=False)};")
        lines.append(f"window.CAST_PROPS = {json.dumps(props_meta, ensure_ascii=False)};")
        lines.append(JS)
        js = pdir / "scenes" / "_cast.js"
        js.parent.mkdir(parents=True, exist_ok=True)
        js.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"made": made, "characters": len(meta), "props": len(props_meta), "preview": str(out_dir / "_preview.png") if items else None,
            "js": str(js) if js else None}
