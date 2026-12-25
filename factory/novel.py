"""Novel (ranobe) → episodes of 1–3 minutes, by code: no LLM, no API, no money.

    python -m factory novel import PROJECT SOURCE [--from N] [--to M] [--delay 1.5]
    python -m factory novel split  PROJECT [--min 60] [--max 180] [--target 120] [--mode auto|chapter]
    python -m factory novel episode PROJECT N          # the source text of episode N → novel/episodes/epNNNN.md
    python -m factory novel status PROJECT

SOURCE is any of:
- a text file (.txt, .md): chapters are found by their headings («Глава 12», «Chapter 12: …», «第12章»);
- a book: .fb2 or .epub;
- a saved web page (.html) or a FOLDER of saved pages (a downloaded site: one chapter per page, natural order);
- a chapter URL with {n}: `https://novelrare.com/novel/forty-millenniums-of-cultivation/chapter-{n}/` with
  --from/--to. One page per --delay seconds, each page kept in novel/raw/, so a re-import reads only new pages.

Files (PROJECT/novel/): chapters/0001.md (`# title`, blank line, paragraphs; `***` = a scene break), book.json,
episodes.json, episodes/ep0001.md. The split block of series.md is rewritten between its markers.

How long an episode is: source words → seconds of the retold video = words / (compression × tempo), where
tempo is the project's measured voice pace (project.tempo, else 2.4 words/s) and compression is how many source
words become one spoken word of the retelling (project.yaml `novel.compression`, default 4). A cut is made at the
best place inside [min, max]: the end of a chapter, then a scene break, then the end of a paragraph that is not in
the middle of a dialogue; a line that ends on «?», «!» or «…» is a small bonus (a cliffhanger). Episodes that are
already made (PROJECT/episodes/epNN exists, or `locked: true` in episodes.json) never move on a re-split.
"""
from __future__ import annotations

import datetime as dt
import html as htmllib
import json
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from html.parser import HTMLParser
from pathlib import Path

from .common import load_yaml, write_json

BREAK = "***"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) creative-factory-novel/0.1"
DEFAULTS = {"episode_sec": [60, 180], "target_sec": None, "compression": 4.0, "words_per_sec": None,
            "mode": "auto", "seasons": []}
NAV = re.compile(r"^(previous|next|prev|table of contents|back to|index|предыдущая|следующая|оглавление|назад|вперёд|"
                 r"комментари|comments?|share|report|bookmark|advertisement|реклама)\b", re.I)
HEAD = re.compile(
    r"^\s*(?:(?:глава|chapter|ch\.|часть|розділ|эпизод|episode|пролог|prologue|эпилог|epilogue)\s*[\dIVXLCDM]*\b"
    r"|[\dIVXLCDM]+\s*[.:]?\s*(?:глава|chapter)\b|第\s*[\d一二三四五六七八九十百千零]+\s*[章回节])", re.I)
SCENE = re.compile(r"^\s*(?:[*⁂•·~#=\-–—_]\s*){3,}\s*$")


# --- reading the source ----------------------------------------------------------------------------------------

def _clean(s: str) -> str:
    s = htmllib.unescape(s).replace("\u00a0", " ").replace("\u200b", "")
    return re.sub(r"[ \t\r\f\v]+", " ", s).strip()


def _paras_of_text(text: str) -> list[str]:
    """Paragraphs of plain text: blank lines split them; a file with one paragraph per line works too."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    blocks = re.split(r"\n\s*\n", text) if re.search(r"\n\s*\n", text) else text.split("\n")
    out = []
    for b in blocks:
        lines = [_clean(x) for x in b.split("\n") if x.strip()]
        # a block whose lines start like dialogue or headings keeps them apart; prose wrapped at 80 is joined
        if len(lines) > 1 and not any(re.match(r"^[—–\-«\"“]", x) or HEAD.match(x) for x in lines[1:]):
            out.append(" ".join(lines))
        else:
            out += lines
    return [BREAK if SCENE.match(p) else p for p in out if p]


def split_chapters(paras: list[str], title: str = "") -> list[dict]:
    """[{title, paras}] cut at heading lines. No heading at all → the whole text is one chapter."""
    chapters, cur = [], None
    for p in paras:
        if len(p) <= 120 and HEAD.match(p):
            cur = {"title": p, "paras": []}
            chapters.append(cur)
        elif cur is None:
            cur = {"title": title or "", "paras": [p]}
            chapters.append(cur)
        else:
            cur["paras"].append(p)
    # a «chapter» with no text is a heading of a part / volume: fold it into the next one's title
    out = []
    for c in chapters:
        if not [p for p in c["paras"] if p != BREAK] and out is not None:
            continue
        out.append(c)
    return out


class _PageText(HTMLParser):
    """Paragraphs of a web page's main text: the container (div / article / section / main) whose paragraphs hold
    the most text wins, so menus, comments and footers are dropped without knowing the site."""
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "blockquote", "pre"}
    BOX = {"div", "article", "section", "main", "body", "td"}
    SKIP = {"script", "style", "nav", "header", "footer", "aside", "form", "noscript", "button", "select", "svg"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, int]] = []      # (tag, box id)
        self.boxes: dict[int, list[str]] = {}
        self.nbox, self.skip, self.buf, self.heads, self.title, self._t = 0, 0, None, [], "", False

    def _box(self) -> int:
        for tag, bid in reversed(self.stack):
            if tag in self.BOX:
                return bid
        return 0

    def handle_starttag(self, tag, attrs):
        if tag in ("br",) and self.buf is not None:
            self.buf.append("\n")
            return
        if tag in ("br", "img", "hr", "meta", "link", "input"):
            if tag == "hr" and not self.skip:
                self.boxes.setdefault(self._box(), []).append(BREAK)
            return
        self.nbox += 1
        self.stack.append((tag, self.nbox))
        if tag in self.SKIP:
            self.skip += 1
        if tag == "title":
            self._t = True
        if tag in self.BLOCK and not self.skip:
            self._flush()
            self.buf = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._t = False
        if tag in self.BLOCK:
            self._flush(tag)
        while self.stack:
            t, _ = self.stack.pop()
            if t in self.SKIP:
                self.skip = max(0, self.skip - 1)
            if t == tag:
                break

    def handle_data(self, data):
        if self._t:
            self.title += data
        elif self.buf is not None and not self.skip:
            self.buf.append(data)
        elif not self.skip and data.strip() and self.stack and self.stack[-1][0] in self.BOX:
            # text straight in a div (sites that use <br><br> instead of <p>)
            self.boxes.setdefault(self._box(), []).extend(x for x in data.split("\n") if x.strip())

    def _flush(self, tag: str | None = None):
        if self.buf is None:
            return
        text = "".join(self.buf)
        self.buf = None
        for line in text.split("\n"):
            line = _clean(line)
            if not line:
                continue
            if tag in ("h1", "h2", "h3", "h4"):
                self.heads.append(line)
            self.boxes.setdefault(self._box(), []).append(line)

    def result(self) -> tuple[str, list[str]]:
        self._flush()
        if not self.boxes:
            return _clean(self.title), []
        best = max(self.boxes.values(), key=lambda ps: sum(len(p) for p in ps if len(p) > 40))
        paras = [BREAK if SCENE.match(p) else p for p in (_clean(x) for x in best) if p and not NAV.match(p)]
        head = next((h for h in self.heads if HEAD.match(h)), None) or (self.heads[0] if self.heads else _clean(self.title))
        if paras and paras[0] == head:
            paras = paras[1:]
        return head, paras


def page_text(raw: str) -> tuple[str, list[str]]:
    p = _PageText()
    p.feed(raw)
    p.close()
    return p.result()


def _read_fb2(path: Path) -> list[dict]:
    root = ET.parse(path).getroot()
    ns = {"f": root.tag.split("}")[0].strip("{")} if root.tag.startswith("{") else {}
    q = (lambda t: f"f:{t}") if ns else (lambda t: t)
    out = []
    for body in root.findall(q("body"), ns):
        if body.get("name") in ("notes", "comments"):
            continue
        for sec in body.iter(f"{{{ns['f']}}}section" if ns else "section"):
            if sec.find(q("section"), ns) is not None:       # only the innermost sections hold the chapters
                continue
            t = sec.find(q("title"), ns)
            title = " ".join(_clean("".join(x.itertext())) for x in t) if t is not None else ""
            paras = []
            for el in sec:
                tag = el.tag.split("}")[-1]
                if tag == "p":
                    paras.append(_clean("".join(el.itertext())))
                elif tag == "empty-line":
                    continue
                elif tag in ("subtitle",) and SCENE.match("".join(el.itertext())):
                    paras.append(BREAK)
                elif tag in ("poem", "cite", "epigraph"):
                    paras += [_clean("".join(v.itertext())) for v in el.iter() if v.tag.split("}")[-1] in ("v", "p")]
            paras = [BREAK if SCENE.match(p) else p for p in paras if p]
            if paras:
                out.append({"title": title, "paras": paras})
    return out


def _read_epub(path: Path) -> list[dict]:
    z = zipfile.ZipFile(path)
    cont = ET.fromstring(z.read("META-INF/container.xml"))
    opf_path = next(e.get("full-path") for e in cont.iter() if e.tag.endswith("rootfile"))
    opf = ET.fromstring(z.read(opf_path))
    base = opf_path.rsplit("/", 1)[0] + "/" if "/" in opf_path else ""
    items = {e.get("id"): e.get("href") for e in opf.iter() if e.tag.endswith("item")}
    spine = [e.get("idref") for e in opf.iter() if e.tag.endswith("itemref")]
    docs = []
    for idref in spine:
        href = items.get(idref)
        if not href:
            continue
        name = (base + href).split("#")[0]
        try:
            raw = z.read(name).decode("utf-8", "replace")
        except KeyError:
            continue
        title, paras = page_text(raw)
        if [p for p in paras if p != BREAK]:
            docs.append({"title": title, "paras": paras})
    # a book that keeps several chapters in one file: split again by the heading lines inside
    flat = []
    for d in docs:
        inner = split_chapters(d["paras"], d["title"])
        flat += inner if len(inner) > 1 else [d]
    return flat


def _natural(p: Path):
    return [int(x) if x.isdigit() else x.lower() for x in re.split(r"(\d+)", p.name)]


def _fetch(url: str, delay: float, last: list[float]) -> str:
    wait = delay - (time.monotonic() - last[0])
    if wait > 0:
        time.sleep(wait)
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en,ru;q=0.8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            data = r.read()
            charset = r.headers.get_content_charset() or "utf-8"
    finally:
        last[0] = time.monotonic()
    return data.decode(charset, "replace")


def read_source(source: str, raw_dir: Path, first: int = 1, last: int | None = None, delay: float = 1.5,
                log=print) -> list[dict]:
    """[{n?, title, paras}] from any SOURCE (see the module doc)."""
    if "{n}" in source:
        if last is None:
            raise ValueError("a URL template needs --to (the last chapter to read)")
        raw_dir.mkdir(parents=True, exist_ok=True)
        out, clock, misses = [], [0.0], 0
        for n in range(first, last + 1):
            cache = raw_dir / f"{n:04d}.html"
            if cache.exists():
                raw = cache.read_text(encoding="utf-8")
            else:
                try:
                    raw = _fetch(source.format(n=n), delay, clock)
                except urllib.error.HTTPError as e:
                    log(f"  chapter {n}: HTTP {e.code}")
                    misses += 1
                    if misses >= 3:
                        log("  three misses in a row: stopped")
                        break
                    continue
                except (urllib.error.URLError, TimeoutError) as e:
                    raise RuntimeError(f"chapter {n}: the site is not reachable ({e}); save the pages and import the folder") from e
                cache.write_text(raw, encoding="utf-8")
            misses = 0
            title, paras = page_text(raw)
            if not paras:
                log(f"  chapter {n}: no text found on the page")
                continue
            out.append({"n": n, "title": title, "paras": paras})
            if n % 25 == 0:
                log(f"  … chapter {n}")
        return out
    path = Path(source)
    if path.is_dir():
        pages = sorted((p for p in path.rglob("*") if p.suffix.lower() in (".html", ".htm", ".xhtml", ".txt")), key=_natural)
        out = []
        for p in pages:
            raw = p.read_text(encoding="utf-8", errors="replace")
            if p.suffix.lower() == ".txt":
                out += split_chapters(_paras_of_text(raw), p.stem)
            else:
                title, paras = page_text(raw)
                if [x for x in paras if x != BREAK]:
                    out.append({"title": title or p.stem, "paras": paras})
        return out
    ext = path.suffix.lower()
    if ext == ".fb2":
        return _read_fb2(path)
    if ext == ".epub":
        return _read_epub(path)
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1251", "utf-16"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    if ext in (".html", ".htm", ".xhtml"):
        title, paras = page_text(text)
        inner = split_chapters(paras, title)
        return inner if len(inner) > 1 else [{"title": title, "paras": paras}]
    return split_chapters(_paras_of_text(text), path.stem)


def _number(title: str) -> int | None:
    m = re.search(r"(\d+)", title or "")
    return int(m.group(1)) if m else None


def words(text: str) -> int:
    cjk = len(re.findall(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]", text))
    return len(re.findall(r"[^\W\d_][\w'’\-]*|\d+", text)) + round(cjk / 1.6)


# --- the project's book ---------------------------------------------------------------------------------------

def ndir(pdir: Path) -> Path:
    return Path(pdir) / "novel"


def book(pdir: Path) -> dict:
    f = ndir(pdir) / "book.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"chapters": []}


def chapter_paras(pdir: Path, n: int) -> tuple[str, list[str]]:
    f = ndir(pdir) / "chapters" / f"{n:04d}.md"
    text = f.read_text(encoding="utf-8")
    head, _, body = text.partition("\n\n")
    return head.lstrip("# ").strip(), [p.strip() for p in body.split("\n\n") if p.strip()]


def import_book(pdir: Path, source: str, first: int = 1, last: int | None = None, delay: float = 1.5, log=print) -> dict:
    """Read SOURCE and write PROJECT/novel/chapters/*.md + book.json. Chapters already there are replaced by
    number, others kept: a big book can be imported in pieces."""
    nd = ndir(pdir)
    (nd / "chapters").mkdir(parents=True, exist_ok=True)
    got = read_source(source, nd / "raw", first, last, delay, log)
    if not got:
        raise RuntimeError(f"no chapters found in {source}")
    b = book(pdir)
    have = {c["n"]: c for c in b["chapters"]}
    numbers_ok = all(c.get("n") or _number(c["title"]) for c in got) and \
        len({c.get("n") or _number(c["title"]) for c in got}) == len(got)
    start = first if "{n}" not in source else None
    for i, c in enumerate(got):
        n = c.get("n") or (_number(c["title"]) if numbers_ok else None) or ((start or 1) + i if start else i + 1)
        # drop a leading / trailing scene break and doubled breaks
        paras = [p for k, p in enumerate(c["paras"]) if not (p == BREAK and (k == 0 or c["paras"][k - 1] == BREAK))]
        while paras and paras[-1] == BREAK:
            paras.pop()
        title = c["title"] or f"Глава {n}"
        (nd / "chapters" / f"{n:04d}.md").write_text(f"# {title}\n\n" + "\n\n".join(paras) + "\n", encoding="utf-8")
        have[n] = {"n": n, "title": title, "words": words(" ".join(paras)), "paras": len(paras),
                   "file": f"chapters/{n:04d}.md"}
    b["chapters"] = [have[k] for k in sorted(have)]
    b["source"] = source
    b["updated"] = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    write_json(nd / "book.json", b)
    return {"imported": len(got), "chapters": len(b["chapters"]), "words": sum(c["words"] for c in b["chapters"]),
            "first": b["chapters"][0]["n"], "last": b["chapters"][-1]["n"]}


# --- the split ---------------------------------------------------------------------------------------------------

def settings(pdir: Path) -> dict:
    from . import project
    proj = project.load(pdir)
    own = proj.get("novel") or {}
    s = {**DEFAULTS, **own}
    if "episode_sec" not in own and (proj.get("series") or {}).get("episode_sec"):
        s["episode_sec"] = proj["series"]["episode_sec"]
    lo, hi = s["episode_sec"]
    s["target_sec"] = s["target_sec"] or round((lo + hi) / 2)
    s["words_per_sec"] = s["words_per_sec"] or project.tempo(pdir) or 2.4
    return s


def _dialogue(p: str) -> bool:
    return bool(re.match(r"^\s*[—–\-«\"“„'‘]", p)) or (p.count("\"") + p.count("“") + p.count("«")) >= 2 and len(p) < 400


def _units(pdir: Path, chapters: list[int]) -> list[dict]:
    units = []
    for n in chapters:
        _, paras = chapter_paras(pdir, n)
        for i, p in enumerate(paras):
            units.append({"ch": n, "i": i, "w": 0 if p == BREAK else words(p), "brk": p == BREAK,
                          "dlg": p != BREAK and _dialogue(p), "text": p})
    return units


def _cut_score(units: list[dict], k: int) -> float:
    """How good it is to end an episode right after unit k (−1 = never)."""
    u, nxt = units[k], units[k + 1] if k + 1 < len(units) else None
    if nxt is None or nxt["ch"] != u["ch"]:
        s = 3.0
    elif u["brk"] or nxt["brk"]:
        s = 2.0
    elif u["dlg"] and nxt["dlg"]:
        return -1                                   # never in the middle of an exchange of lines
    elif nxt["text"][:1].islower():
        return -1                                   # the next paragraph continues this sentence
    else:
        s = 1.0
    if not u["brk"] and re.search(r"[?!…]+[»\"”']?\s*$|\.\.\.[»\"”']?\s*$", u["text"]):
        s += 0.5
    return s


def _plan(units: list[dict], s: dict, sec_of) -> list[tuple[int, int, str]]:
    """[(first unit, last unit, why the cut is there)] for one season's units."""
    lo, hi = s["episode_sec"]
    target = s["target_sec"]
    out, a, n = [], 0, len(units)
    while a < n:
        best, total, k = None, 0.0, a
        while k < n:
            total += sec_of(units[k]["w"])
            if total > hi * 1.0 and best is not None:
                break
            if total >= lo or k == n - 1:
                sc = _cut_score(units, k) if k < n - 1 else 3.0
                if sc >= 0:
                    val = sc - 1.5 * abs(total - target) / target
                    if s["mode"] == "chapter" and sc >= 3:
                        val += 10                     # one chapter = one episode, unless it is too long
                    if best is None or val > best[0]:
                        best = (val, k, total, sc)
                    if s["mode"] == "chapter" and sc >= 3 and total >= lo:
                        break
            if total > hi * 1.6:                      # a monster paragraph run with no allowed cut: take the last ok one
                break
            k += 1
        if best is None:                              # nothing allowed inside the window: cut at the window's end
            k2, tot = a, 0.0
            while k2 < n - 1 and tot + sec_of(units[k2]["w"]) <= hi:
                tot += sec_of(units[k2]["w"])
                k2 += 1
            best = (0, max(a, k2 - 1 if k2 > a else a), tot, 0.0)
        _, k, total, sc = best
        why = {3.0: "chapter_end", 3.5: "chapter_end"}.get(sc) or ("scene_break" if sc >= 2 else "paragraph" if sc >= 1 else "forced")
        out.append((a, k, why))
        a = k + 1
    # a short tail is glued to the episode before it when that stays reasonable
    if len(out) > 1:
        a, k, why = out[-1]
        tail = sum(sec_of(u["w"]) for u in units[a:k + 1])
        pa, pk, pwhy = out[-2]
        prev = sum(sec_of(u["w"]) for u in units[pa:pk + 1])
        if tail < lo and prev + tail <= hi * 1.15:
            out[-2:] = [(pa, k, why)]
    return out


def _season_of(n: int, seasons: list[dict]) -> int:
    for s in seasons or []:
        a, b = s["chapters"]
        if a <= n <= b:
            return int(s["season"])
    return 1


def _made(pdir: Path) -> set[int]:
    eps = Path(pdir) / "episodes"
    return {int(m.group(1)) for d in eps.glob("ep*") if (m := re.match(r"ep(\d+)$", d.name))} if eps.is_dir() else set()


def split(pdir: Path, lo: float | None = None, hi: float | None = None, target: float | None = None,
          mode: str | None = None) -> dict:
    s = settings(pdir)
    if lo or hi:
        s["episode_sec"] = [lo or s["episode_sec"][0], hi or s["episode_sec"][1]]
    if target:
        s["target_sec"] = target
    if mode:
        s["mode"] = mode
    if (lo or hi) and not target:
        s["target_sec"] = target or round(sum(s["episode_sec"]) / 2)
    b = book(pdir)
    if not b["chapters"]:
        raise RuntimeError("no chapters yet: `novel import` first")
    per = s["compression"] * s["words_per_sec"]

    def sec_of(w):
        return w / per

    old = _read_episodes(pdir)
    made = _made(pdir)
    keep = [e for e in old.get("episodes", []) if e.get("locked") or e["ep"] in made]
    keep.sort(key=lambda e: e["ep"])
    # everything after the last kept episode is split again
    after = None
    if keep:
        last = keep[-1]["parts"][-1]
        after = (last["ch"], last["to"])
    chapters = [c["n"] for c in b["chapters"]]
    by_season: dict[int, list[int]] = {}
    for n in chapters:
        by_season.setdefault(_season_of(n, s["seasons"]), []).append(n)
    episodes = [dict(e, locked=True) for e in keep]
    nxt = (keep[-1]["ep"] + 1) if keep else 1
    for season in sorted(by_season):
        units = _units(pdir, by_season[season])
        if after:
            units = [u for u in units if (u["ch"], u["i"]) > after]
        if not units:
            continue
        for a, k, why in _plan(units, s, sec_of):
            us = units[a:k + 1]
            parts = []
            for u in us:
                if parts and parts[-1]["ch"] == u["ch"]:
                    parts[-1]["to"] = u["i"]
                else:
                    parts.append({"ch": u["ch"], "from": u["i"], "to": u["i"]})
            w = sum(u["w"] for u in us)
            last_text = next((u["text"] for u in reversed(us) if not u["brk"]), "")
            episodes.append({"ep": nxt, "season": season, "parts": parts, "words": w,
                             "est_sec": round(sec_of(w)), "cut": why,
                             "hook": bool(re.search(r"[?!…]+[»\"”']?\s*$|\.\.\.[»\"”']?\s*$", last_text)),
                             "first": next((u["text"] for u in us if not u["brk"]), "")[:90]})
            nxt += 1
    data = {"settings": {k: s[k] for k in ("episode_sec", "target_sec", "compression", "words_per_sec", "mode")},
            "made": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "episodes": episodes}
    write_json(ndir(pdir) / "episodes.json", data)
    _series_block(pdir, data)
    secs = [e["est_sec"] for e in episodes if not e.get("locked")]
    return {"episodes": len(episodes), "kept": len(keep), "new": len(secs),
            "min_sec": min(secs) if secs else 0, "max_sec": max(secs) if secs else 0,
            "hours": round(sum(e["est_sec"] for e in episodes) / 3600, 1),
            "short": sum(1 for x in secs if x < s["episode_sec"][0]), "long": sum(1 for x in secs if x > s["episode_sec"][1])}


def _read_episodes(pdir: Path) -> dict:
    f = ndir(pdir) / "episodes.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"episodes": []}


def _chapters_label(e: dict) -> str:
    a, b = e["parts"][0], e["parts"][-1]
    ra = f"{a['ch']}" + (f"¶{a['from'] + 1}" if a["from"] else "")
    if a["ch"] == b["ch"]:
        return ra + (f"–¶{b['to'] + 1}" if a["from"] or not _whole_end(e) else "")
    return f"{ra}–{b['ch']}" + ("" if _whole_end(e) else f"¶{b['to'] + 1}")


def _whole_end(e: dict) -> bool:
    return e["cut"] == "chapter_end"


def _mmss(sec: float) -> str:
    return f"{int(sec) // 60}:{int(sec) % 60:02d}"


BEGIN, END = "<!-- novel:split:begin (written by `factory novel split`, do not edit by hand) -->", "<!-- novel:split:end -->"


def _series_block(pdir: Path, data: dict, rows: int = 60) -> None:
    eps = data["episodes"]
    todo = [e for e in eps if not e.get("locked")]
    st = data["settings"]
    lines = [BEGIN, "## Episodes (auto split)", "",
             f"{len(eps)} episodes, ≈{round(sum(e['est_sec'] for e in eps) / 3600, 1)} h; target {st['episode_sec'][0]}–"
             f"{st['episode_sec'][1]} s, compression {st['compression']}, {st['words_per_sec']} words/s, mode {st['mode']}. "
             f"Source of an episode: `python -m factory novel episode <project> N` → `novel/episodes/epNNNN.md`.", "",
             "| ep | season | chapters | ≈ | cut | hook | starts with |", "|---|---|---|---|---|---|---|"]
    show = [e for e in eps if e.get("locked")][-3:] + todo[:rows]
    for e in show:
        lines.append(f"| {e['ep']}{' ✓' if e.get('locked') else ''} | {e['season']} | {_chapters_label(e)} | {_mmss(e['est_sec'])} | "
                     f"{e['cut']} | {'?!' if e['hook'] else ''} | {e['first'][:60].replace('|', '/')} |")
    if len(todo) > rows:
        lines.append(f"| … | | {len(todo) - rows} more in novel/episodes.json | | | | |")
    lines.append(END)
    f = Path(pdir) / "series.md"
    text = f.read_text(encoding="utf-8") if f.exists() else "# Series\n"
    block = "\n".join(lines)
    if BEGIN in text and END in text:
        text = text[:text.index(BEGIN)] + block + text[text.index(END) + len(END):]
    else:
        text = text.rstrip() + "\n\n" + block + "\n"
    f.write_text(text, encoding="utf-8")


def episode_text(pdir: Path, n: int) -> Path:
    """The source of episode N as one file for the planner, with who and where from cast.yaml."""
    from . import cast as castmod
    data = _read_episodes(pdir)
    e = next((x for x in data["episodes"] if x["ep"] == n), None)
    if not e:
        raise ValueError(f"no episode {n} in novel/episodes.json (`novel split` first)")
    body, titles = [], []
    for part in e["parts"]:
        title, paras = chapter_paras(pdir, part["ch"])
        titles.append(title)
        frag = paras[part["from"]:part["to"] + 1]
        note = "" if part["from"] == 0 and part["to"] == len(paras) - 1 else f" (¶{part['from'] + 1}–{part['to'] + 1} of {len(paras)})"
        body.append(f"### {title}{note}\n\n" + "\n\n".join(frag))
    text = "\n\n".join(body)
    chapter = e["parts"][0]["ch"]
    cast = castmod.load(pdir)
    who = castmod.who(cast, text, chapter)
    head = [f"# Episode {n} · season {e['season']} · chapters {_chapters_label(e)} · ≈{_mmss(e['est_sec'])}",
            f"<!-- {e['words']} source words; cut: {e['cut']}{'; ends on a hook' if e['hook'] else ''} -->", ""]
    head += castmod.who_md(who) + [""]
    head.append("## Source text (retell in our own words, never read it out)")
    out = ndir(pdir) / "episodes" / f"ep{n:04d}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(head) + "\n\n" + text + "\n", encoding="utf-8")
    return out


def status(pdir: Path) -> dict:
    b = book(pdir)
    eps = _read_episodes(pdir)["episodes"]
    return {"chapters": len(b["chapters"]), "words": sum(c["words"] for c in b["chapters"]),
            "range": f"{b['chapters'][0]['n']}–{b['chapters'][-1]['n']}" if b["chapters"] else "—",
            "source": b.get("source", "—"), "episodes": len(eps), "made": sum(1 for e in eps if e.get("locked")),
            "hours": round(sum(e["est_sec"] for e in eps) / 3600, 1), "settings": settings(pdir)}


def load_project_yaml(pdir: Path) -> dict:
    return load_yaml(Path(pdir) / "project.yaml") or {}
