"""YouTube Studio upload by code: the full final, no size limit, no agent tokens.

The user's own Chrome (channel "chrome") runs with a separate profile per project and platform
(`.cache/publish_profile/<project>/youtube`, gitignored): every project posts to its own account.
`login()` opens that profile as a plain Chrome window,
not under Playwright, so Google sees an ordinary browser; the user signs in there once and the session
stays in the profile. `upload()` then drives YouTube Studio with Playwright in that profile.

Selectors are YouTube Studio's element ids/names, which do not depend on the interface language.
Any step that fails saves `EP/publish_error.png` and raises: the agent looks at it and tells the user.
"""
from __future__ import annotations

import re
import subprocess
import time
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / ".cache" / "publish_profile"
STUDIO = "https://studio.youtube.com"
UPLOAD = "https://www.youtube.com/upload"
CHROME_PATHS = [Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
                Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
                Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"),
                Path("/usr/bin/google-chrome")]


class NeedLogin(RuntimeError):
    pass


def in_studio(url: str) -> bool:
    """The sign-in page carries the Studio address in its `continue=`: only the host counts."""
    return urlparse(url).hostname == "studio.youtube.com"


def chrome_exe() -> Path:
    for p in CHROME_PATHS:
        if p.exists():
            return p
    raise RuntimeError("Google Chrome не найден: установи Chrome")


def profile_dir(project: str, platform: str) -> Path:
    """One Chrome profile per project and platform: the project's own account there."""
    if not project or "/" in project or "\\" in project or project.startswith("."):
        raise ValueError(f"bad project name for a profile: {project!r}")
    return PROFILES / project / platform


def profile(project: str) -> Path:
    return profile_dir(project, "youtube")


def open_login(profile: Path, url: str) -> None:
    """A plain Chrome window with the profile: the user signs in there and closes it."""
    profile.mkdir(parents=True, exist_ok=True)
    subprocess.Popen([str(chrome_exe()), f"--user-data-dir={profile}", "--no-first-run", url])


def login(project: str) -> None:
    open_login(profile(project), STUDIO)


def _context(p, profile: Path):
    profile.mkdir(parents=True, exist_ok=True)
    return p.chromium.launch_persistent_context(
        str(profile), channel="chrome", headless=False, viewport=None,
        ignore_default_args=["--enable-automation"],
        args=["--disable-blink-features=AutomationControlled", "--no-first-run"])


def logged_in(project: str) -> bool:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = _context(p, profile(project))
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(STUDIO, wait_until="domcontentloaded")
            page.wait_for_timeout(3000)
            return in_studio(page.url)
        finally:
            ctx.close()


def _wait_upload_done(page, timeout_s: int) -> None:
    """The upload bar says a percent while bytes are still going; closing the browser then kills the upload."""
    label = page.locator("ytcp-video-upload-progress .progress-label")
    end = time.time() + timeout_s
    while time.time() < end:
        text = label.first.inner_text() if label.count() else ""
        if text and "%" not in text:
            return
        page.wait_for_timeout(2000)
    raise RuntimeError(f"загрузка не закончилась за {timeout_s} с")


def _schedule(page, publish_at: str) -> None:
    """Visibility step: «Schedule» with the date and time (local, `YYYY-MM-DD HH:MM`) in the account's time zone.

    The date picker takes the date as text in the Studio's language («19 дек. 2026 г.»): the string is made
    by the page's own Intl with the page's language, then read back from the dialog."""
    day, hm = publish_at.split()
    y, m, d = (int(x) for x in day.split("-"))
    page.locator("#second-container-expand-button").click()
    page.wait_for_timeout(1000)
    page.locator("#datepicker-trigger").click()
    page.wait_for_timeout(800)
    text = page.evaluate("""([y, m, d]) => new Intl.DateTimeFormat(document.documentElement.lang || navigator.language,
        {day: 'numeric', month: 'short', year: 'numeric'}).format(new Date(y, m - 1, d))""", [y, m, d])
    box = page.locator("ytcp-date-picker tp-yt-paper-input input").first
    box.fill(text)
    box.press("Enter")
    page.wait_for_timeout(800)
    t = page.locator("#time-of-day-container input")
    t.fill(hm)
    t.press("Enter")
    page.wait_for_timeout(800)
    shown = page.locator("ytcp-video-visibility-select #second-container").inner_text()
    norm = lambda s: " ".join(s.replace("\u202f", " ").replace("\xa0", " ").split())   # noqa: E731
    if norm(text) not in norm(shown) or t.input_value() != hm:
        raise RuntimeError(f"дата публикации не встала: хотели {text} {hm}, на странице {norm(shown)!r} {t.input_value()}")


def upload(pack: dict, shot: Path, timeout_s: int = 1800) -> str:
    """Upload `pack['video']` with its texts; returns the video link."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = _context(p, profile(pack["project"]))
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(60_000)
        try:
            page.goto(UPLOAD, wait_until="domcontentloaded")         # opens Studio with the upload dialog
            page.wait_for_timeout(3000)
            if not in_studio(page.url):
                raise NeedLogin("YouTube Studio просит вход: `factory publish EP --login` (вход этого проекта), войти, закрыть окно")
            page.locator("ytcp-uploads-file-picker input[type=file]").set_input_files(pack["video"])
            title = page.locator("#title-textarea #textbox")
            title.wait_for()
            title.click()
            title.fill(pack["title"])
            desc = page.locator("#description-textarea #textbox")
            desc.click()
            desc.fill(pack["description"])
            kids = "VIDEO_MADE_FOR_KIDS_MFK" if pack.get("made_for_kids") else "VIDEO_MADE_FOR_KIDS_NOT_MFK"
            page.locator(f'tp-yt-paper-radio-button[name="{kids}"]').click()
            if pack.get("altered_content"):
                page.locator("#toggle-button").click()                  # Show more
                page.locator('tp-yt-paper-radio-button[name="VIDEO_HAS_ALTERED_CONTENT_YES"]').click()
            for _ in range(3):                                          # Details -> Elements -> Checks -> Visibility
                nxt = page.locator("#next-button")
                nxt.click()
                page.wait_for_timeout(1500)
            if pack.get("publish_at"):
                _schedule(page, pack["publish_at"])
            else:
                vis = {"public": "PUBLIC", "unlisted": "UNLISTED", "private": "PRIVATE"}[pack.get("visibility", "public")]
                page.locator(f'tp-yt-paper-radio-button[name="{vis}"]').click()
            link = page.locator("ytcp-video-info a[href*='youtu']").first.get_attribute("href") or ""
            _wait_upload_done(page, timeout_s)
            page.locator("#done-button").click()
            page.wait_for_timeout(5000)
            if not re.search(r"youtu\.?be", link):
                raise RuntimeError("ссылка на видео не найдена на странице")
            return link.strip()
        except Exception:
            try:
                page.screenshot(path=str(shot))
                shot.with_suffix(".html").write_text(page.content(), encoding="utf-8")   # the real element ids
            except Exception:
                pass
            raise
        finally:
            ctx.close()


def set_visibility(project: str, video_id: str, visibility: str, shot: Path) -> str:
    """Change an uploaded video's visibility on its Studio edit page; returns what the page shows after saving."""
    from playwright.sync_api import sync_playwright
    name = {"public": "PUBLIC", "unlisted": "UNLISTED", "private": "PRIVATE"}[visibility]
    with sync_playwright() as p:
        ctx = _context(p, profile(project))
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(60_000)
        try:
            page.goto(f"{STUDIO}/video/{video_id}/edit", wait_until="domcontentloaded")
            page.wait_for_timeout(4000)
            if not in_studio(page.url):
                raise NeedLogin("YouTube Studio просит вход: `factory publish EP --login` (вход этого проекта), войти, закрыть окно")
            page.locator("ytcp-video-metadata-visibility #select-button, ytcp-video-metadata-visibility").first.click()
            page.locator(f'tp-yt-paper-radio-button[name="{name}"]').click()
            page.locator("ytcp-video-visibility-select #save-button, #save-button").first.click()   # the dialog's «Готово»
            page.wait_for_timeout(1000)
            page.locator("ytcp-button#save").click()                                             # the page's «Сохранить»
            page.wait_for_timeout(5000)
            page.reload(wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            return page.locator("ytcp-video-metadata-visibility").first.inner_text().strip()
        except Exception:
            try:
                page.screenshot(path=str(shot))
                shot.with_suffix(".html").write_text(page.content(), encoding="utf-8")
            except Exception:
                pass
            raise
        finally:
            ctx.close()
