"""Free art packs for the scenes: library/packs.yaml -> <packs dir>/<name>/ (outside git).

    python -m factory.packs [NAME ...] [--dir D:/creative-factory/packs]

Uses the ordinary free download of an itch.io page («No thanks, just take me to the downloads»); a pack that
costs money is reported and skipped, nothing is ever paid. Each pack gets SOURCE.txt (page, licence, files, date).
Standard library + pyyaml only.
"""
from __future__ import annotations

import argparse
import datetime
import http.cookiejar
import json
import re
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
MAX_FILE = 400 * 1024 * 1024
WANTED = (".zip", ".png", ".gif", ".rar", ".7z", ".aseprite", ".txt")


def _opener():
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    op.addheaders = [("User-Agent", "video-conveyor/packs (asset download)")]
    return op


def _csrf(html: str) -> str:
    m = re.search(r'name="csrf_token"[^>]*(?:value|content)="([^"]+)"', html) or re.search(r'(?:value|content)="([^"]+)"[^>]*name="csrf_token"', html)
    return m.group(1) if m else ""


def _post(op, url: str, data: dict) -> dict:
    with op.open(urllib.request.Request(url, urllib.parse.urlencode(data).encode()), timeout=120) as r:
        return json.loads(r.read().decode("utf-8"))


def uploads(html: str) -> list[tuple[str, str]]:
    """(upload id, file name) of every download button on the page."""
    out, seen = [], set()
    for m in re.finditer(r'data-upload_id="(\d+)"', html):
        if m.group(1) in seen:
            continue
        seen.add(m.group(1))
        near = html[max(0, m.start() - 1500): m.end() + 1500]
        names = [(abs(n.start() - 1500), n.group(1)) for n in re.finditer(r'class="name"[^>]*title="([^"]+)"|title="([^"]+)"[^>]*class="name"', near) if n.group(1)]
        out.append((m.group(1), min(names)[1] if names else f"{m.group(1)}.bin"))
    return out


def safe_extract(zp: Path, to: Path) -> int:
    n = 0
    with zipfile.ZipFile(zp) as z:
        for i in z.infolist():
            dest = (to / i.filename).resolve()
            if not str(dest).startswith(str(to.resolve())) or i.is_dir():
                continue
            if dest.suffix.lower() in (".exe", ".bat", ".cmd", ".ps1", ".msi", ".dll", ".js", ".vbs", ".lnk", ".scr"):
                continue                                             # art only: nothing that can run
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(i))
            n += 1
    return n


def fetch(name: str, spec: dict, base: Path) -> str:
    out = base / name
    if (out / "SOURCE.txt").exists():
        return "already here"
    op, url = _opener(), spec["url"].rstrip("/")
    html = op.open(url, timeout=60).read().decode("utf-8", "replace")
    token, files, ref = _csrf(html), uploads(html), url
    if not files or "purchase_banner" in html and "buy_btn" in html:
        try:
            page = _post(op, url + "/download_url", {"csrf_token": token}).get("url")
        except Exception as e:                                       # noqa: BLE001
            return f"no free download ({e})"
        if not page:
            return "no free download (paid)"
        html = op.open(page, timeout=60).read().decode("utf-8", "replace")
        token, files, ref = _csrf(html) or token, uploads(html), page
    got = []
    out.mkdir(parents=True, exist_ok=True)
    for uid, fname in files:
        bare = not re.search(r"\.[A-Za-z][A-Za-z0-9]{1,8}$", fname)              # a file shown by its title, without an extension
        if not (bare or fname.lower().endswith(WANTED)) or re.search(r"godot|phaser|unity|source videos|sfx", fname, re.I) and len(files) > 1:
            continue
        # the free page's own button: no key is needed for a pay-what-you-want file (a key belongs to a purchase)
        src = "game_download" if "/download/" in ref else "view_game"
        r = _post(op, f"{url}/file/{uid}?source={src}&as_props=1&after_download_lightbox=true", {"csrf_token": token})
        if not r.get("url"):
            got.append(f"{fname}: {r.get('errors') or 'no url'}")
            continue
        with op.open(r["url"], timeout=300) as resp:
            data = resp.read(MAX_FILE + 1)
        if len(data) > MAX_FILE:
            got.append(f"{fname}: too big, skipped")
            continue
        if bare:
            fname += ".zip" if data[:2] == b"PK" else ".png" if data[:4] == b"\x89PNG" else ".bin"
        dest = out / re.sub(r"[^\w. ()-]+", "_", fname)
        dest.write_bytes(data)
        n = safe_extract(dest, out / dest.stem) if dest.suffix.lower() == ".zip" else 1
        got.append(f"{fname}: {len(data) // 1024} KB, {n} files")
    ok = [g for g in got if " files" in g]
    if ok:
        lic = re.search(r"(Asset license|License)</td>\s*<td>(.*?)</td>", html, re.S)
        (out / "SOURCE.txt").write_text("\n".join([f"page: {url}", f"license (library/packs.yaml): {spec.get('license')}",
            f"license on the page: {re.sub('<[^>]+>', '', lic.group(2)) if lic else 'see the page'}",
            f"downloaded: {datetime.date.today()}", *got]) + "\n", encoding="utf-8")
    return "; ".join(got) or f"nothing to take ({[f for _, f in files]})"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="factory.packs")
    ap.add_argument("names", nargs="*")
    ap.add_argument("--dir", default="D:/creative-factory/packs")
    a = ap.parse_args(argv)
    packs = yaml.safe_load((ROOT / "library" / "packs.yaml").read_text(encoding="utf-8"))["packs"]
    for name, spec in packs.items():
        if a.names and name not in a.names:
            continue
        try:
            print(f"{name}: {fetch(name, spec, Path(a.dir))}", flush=True)
        except Exception as e:                                       # noqa: BLE001 - one dead page never stops the rest
            print(f"{name}: FAILED {type(e).__name__}: {e}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
