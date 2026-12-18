"""TikTok Studio upload by code: the same way as `yt_upload` (the user's Chrome, a profile per project
`.cache/publish_profile/<project>/tiktok`, one sign-in by the user with `login()`), the full final, no size limit."""
from __future__ import annotations

import time
from pathlib import Path
from urllib.parse import urlparse

from .yt_upload import NeedLogin, _context, open_login, profile_dir

UPLOAD = "https://www.tiktok.com/tiktokstudio/upload"


def profile(project: str) -> Path:
    return profile_dir(project, "tiktok")


def login(project: str) -> None:
    open_login(profile(project), UPLOAD)


def in_studio(url: str) -> bool:
    u = urlparse(url)
    return u.hostname == "www.tiktok.com" and u.path.startswith("/tiktokstudio")


def logged_in(project: str) -> bool:
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        ctx = _context(p, profile(project))
        try:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.goto(UPLOAD, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            return in_studio(page.url)
        finally:
            ctx.close()


CONTENT = "https://www.tiktok.com/tiktokstudio/content"
VISIBILITY_OPTION = {"public": '[id=\'option-"0"\']', "private": '[id=\'option-"1"\']', "friends": '[id=\'option-"2"\']'}


class NeedConsent(RuntimeError):
    """TikTok asks a one-time consent the user has to give (accepting terms is the user's, not the agent's)."""


def _norm(s: str) -> str:
    return " ".join(s.split())


def _type_caption(page, caption: str, tries: int = 3) -> None:
    """The caption box is a Draft.js editor: typing letter by letter loses letters there, so every line is
    inserted whole (`insert_text`), with Enter between lines. Hashtags in plain text are still hashtags on
    TikTok. The box is emptied and read back; a mismatch is typed again."""
    box = page.locator('[data-e2e="caption_container"] .public-DraftEditor-content')
    got = ""
    for _ in range(tries):
        _dismiss_checks_offer(page)
        box.click()
        for _ in range(5):                                   # the file name is there first
            page.keyboard.press("Control+A")
            page.keyboard.press("Delete")
            page.wait_for_timeout(300)
            if not _norm(box.inner_text()):
                break
        lines = caption.split("\n")
        for i, line in enumerate(lines):
            if line:
                page.keyboard.insert_text(line)
                page.wait_for_timeout(200)
            if i < len(lines) - 1:
                page.keyboard.press("Enter")
        page.wait_for_timeout(800)
        got = box.inner_text()
        if _norm(got) == _norm(caption):
            return
    raise RuntimeError(f"подпись встала не так: {got[:160]!r}")


def _dismiss_checks_offer(page) -> None:
    """«Turn on automatic content checks?» is an account setting: closed with Cancel, never turned on here."""
    dlg = page.locator("[role=dialog]").filter(has=page.locator('input[type="checkbox"]'))
    if dlg.count() and dlg.first.is_visible():
        dlg.first.get_by_role("button").filter(has_text="Cancel").first.click()
        page.wait_for_timeout(800)


def _wait_uploaded(page, timeout_s: int) -> None:
    status = page.locator('[data-e2e="upload_status_container"]')
    post = page.locator('[data-e2e="post_video_button"]')
    end = time.time() + timeout_s
    while time.time() < end:
        text = status.inner_text() if status.count() else ""
        if "%" not in text and post.is_enabled() and post.get_attribute("aria-disabled") != "true":
            return
        page.wait_for_timeout(2000)
    raise RuntimeError(f"загрузка в TikTok не закончилась за {timeout_s} с")


def _latest_post_link(page, caption: str) -> str:
    page.goto(CONTENT, wait_until="domcontentloaded")
    page.wait_for_timeout(6000)
    first_line = _norm(caption.split("\n")[0])[:40]
    for a in page.locator('a[href*="/video/"]').all():
        row = a.locator("xpath=ancestor::*[self::tr or @data-tt][1]")
        text = _norm((row.inner_text() if row.count() else a.inner_text()) or "")
        if not first_line or first_line[:25] in text or not text:
            href = a.get_attribute("href") or ""
            return href if href.startswith("http") else "https://www.tiktok.com" + href
    raise RuntimeError("пост не найден в списке TikTok Studio → Content")


def upload(pack: dict, shot: Path, timeout_s: int = 1800) -> str:
    """Post `pack['video']` with its caption; returns the post link."""
    from playwright.sync_api import sync_playwright
    if pack.get("publish_at"):
        raise RuntimeError("отложенная публикация в TikTok ещё не подключена")
    with sync_playwright() as p:
        ctx = _context(p, profile(pack["project"]))
        page = ctx.pages[0] if ctx.pages else ctx.new_page()
        page.set_default_timeout(60_000)
        try:
            page.goto(UPLOAD, wait_until="domcontentloaded")
            page.wait_for_timeout(5000)
            if not in_studio(page.url):
                raise NeedLogin("TikTok просит вход: `factory publish EP --platform tiktok --login` (вход этого проекта), войти, закрыть окно")
            page.locator("input[type=file]").first.set_input_files(pack["video"])
            page.locator('[data-e2e="post_video_button"]').wait_for()
            page.wait_for_timeout(4000)
            _dismiss_checks_offer(page)
            _type_caption(page, pack["caption"])
            _dismiss_checks_offer(page)
            vis = pack.get("visibility", "public")            # always chosen: the form may keep the last choice
            page.locator('[data-e2e="video_visibility_container"] button').first.click()
            page.locator(VISIBILITY_OPTION[vis]).click()
            page.wait_for_timeout(500)
            if pack.get("ai_label"):
                page.locator('[data-e2e="advanced_settings_container"]').get_by_role("button").first.click()
                sw = page.locator('[data-e2e="aigc_container"] input[type=checkbox]').first
                if not sw.is_checked():
                    sw.check(force=True)
            _wait_uploaded(page, timeout_s)
            _dismiss_checks_offer(page)
            page.locator('[data-e2e="post_video_button"]').click()
            page.wait_for_timeout(3000)
            now = page.locator("[role=dialog] button").filter(has_text="Post now")   # «checks still running, post anyway?»
            if now.count() and now.first.is_visible():
                now.first.click()
            page.wait_for_url(lambda u: "/tiktokstudio/upload" not in u, timeout=120_000)
            return _latest_post_link(page, pack["caption"])
        except Exception:
            try:
                page.screenshot(path=str(shot))
                shot.with_suffix(".html").write_text(page.content(), encoding="utf-8")
            except Exception:
                pass
            raise
        finally:
            ctx.close()
