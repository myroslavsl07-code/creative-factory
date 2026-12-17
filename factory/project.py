"""Projects: one folder per video type / style, so the tool itself stays generic.

    projects/<slug>/            (gitignored: your projects are yours, the repo is the tool)
      project.yaml              goal, audience, platform, CTA, presenter, voice, budget
      theme.yaml                the project's palette and style (approved: when you sign it off)
      scenes/                   optional: project-only scene templates, override library/scenes
      assets/                   style references, palette images, logos
      storyboards/              one YAML per video (made by hand)
      episodes/<id>/            one video made by /video: brief, plan, storyboard, debate, QA
      runs/                     rendered videos, reports
    examples/<slug>/            same layout, tracked in git (the demo project)

Anything a project does not define falls back to library/ (scenes, rules, base themes).
"""
from __future__ import annotations

import datetime as dt
import json
import re
import statistics
import shutil
from pathlib import Path

from .common import LIBRARY, ROOT, load_yaml  # noqa: F401  (load_yaml re-exported for the CLI)

PROJECTS = ROOT / "projects"
EXAMPLES = ROOT / "examples"
MARKER = "project.yaml"
SUBDIRS = ("scenes", "assets", "storyboards", "episodes", "runs")


def for_path(path: Path | str) -> Path | None:
    """The project a file belongs to: the nearest parent folder holding project.yaml."""
    p = Path(path).resolve()
    for d in [p, *p.parents] if p.is_dir() else p.parents:
        if (d / MARKER).exists():
            return d
    return None


def find(name: str | Path) -> Path:
    """A project by folder path or by slug (projects/ first, then examples/)."""
    p = Path(name)
    if (p / MARKER).exists():
        return p.resolve()
    for base in (PROJECTS, EXAMPLES):
        if (base / str(name) / MARKER).exists():
            return (base / str(name)).resolve()
    raise FileNotFoundError(f"no project {name!r} in projects/ or examples/")


def load(pdir: Path) -> dict:
    data = load_yaml(pdir / MARKER) or {}
    data["_dir"] = str(pdir)
    return data


def all_projects() -> list[dict]:
    out = []
    for base in (PROJECTS, EXAMPLES):
        for d in sorted(base.glob(f"*/{MARKER}")):
            out.append({**load(d.parent), "_example": base == EXAMPLES})
    return out


def theme_path(pdir: Path) -> Path | None:
    t = pdir / "theme.yaml"
    return t if t.exists() else None


def scene_dirs(pdir: Path | None) -> list[Path]:
    """Where scene templates are looked up, in order: the project's own, then the shared library."""
    dirs = [pdir / "scenes"] if pdir and (pdir / "scenes").is_dir() else []
    return dirs + [LIBRARY / "scenes"]


def runs_dir(pdir: Path | None) -> Path:
    return (pdir / "runs") if pdir else ROOT / "runs"


def tempo(pdir: Path | None, last: int = 5) -> float | None:
    """The project's measured voice tempo, words per second: the median `speech_pace` of its latest
    `last` rendered runs (runs/*/results.json). None when the project has no rendered run yet.
    A fixed guess was off by a fifth (ep08: forecast 104 s, got 86 s), so lint plans with this instead."""
    if not pdir or not (pdir / "runs").is_dir():
        return None
    paces: list[float] = []
    for run in sorted((p for p in (pdir / "runs").iterdir() if p.is_dir()), reverse=True):   # names start with a timestamp
        try:
            results = json.loads((run / "results.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        for res in results.values() if isinstance(results, dict) else []:
            for check in ((res or {}).get("qa") or {}).get("checks", []) if isinstance(res, dict) else []:
                m = re.match(r"([\d.]+) words/s", str(check.get("detail", ""))) if check.get("check") == "speech_pace" else None
                if m and float(m.group(1)) > 0:
                    paces.append(float(m.group(1)))
        if len(paces) >= last:
            break
    return round(statistics.median(paces[:last]), 2) if paces else None


UK_LATIN = {"а": "a", "б": "b", "в": "v", "г": "h", "ґ": "g", "д": "d", "е": "e", "є": "ie", "ж": "zh", "з": "z",
            "и": "y", "і": "i", "ї": "i", "й": "i", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p",
            "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "х": "kh", "ц": "ts", "ч": "ch", "ш": "sh",
            "щ": "shch", "ь": "", "ю": "iu", "я": "ia", "ё": "e", "ы": "y", "э": "e", "ъ": ""}


def slugify(text: str) -> str:
    """Folder name from any title: Ukrainian/Russian letters are transliterated, not dropped."""
    latin = "".join(UK_LATIN.get(ch, ch) for ch in text.lower())
    s = re.sub(r"[^a-z0-9]+", "-", latin).strip("-")
    return s or "project"


PROJECT_TEMPLATE = """# Проект: {name}
# Один проект = один тип роликов и один стиль. Все ключи и умолчания: docs/project_settings.md
name: {name_q}
slug: {slug}
created: "{created}"
format: пиксель-арт 9:16, ведущий у доски + анимированные сцены
genre: ""            # жанр историй: хоррор | комедия | истории с работы | семейная драма | любой свой
tone: ""             # как рассказывать: жутко и тихо | весело и быстро | сухо, с иронией ...
goal: подписаться, чтобы смотреть следующие серии
audience: 16–30 лет, зрители TikTok
platforms: [tiktok]
language: ru
cta: Подпишись — дальше следующая серия
hook: false          # false — без плашки-хука, история с первой секунды
series:
  topic: ""
  file: series.md    # сюжеты и факты с источниками: «Факты к серии N», «НЕ использовать»
  fact_sources: [Wikipedia]
  fact_check: true
  next_hook: true    # финал серии — вопрос-хук на следующую
  story_parts_min: 2 # одна история — минимум столько серий: обрыв на самом напряжённом месте, продолжение в профиле
  names: invent      # invent — если в источнике нет имён, герои получают обычные имена; keep — только имена из источника
  episodes: []
rules:
  max_duration_sec: 110
  min_duration_sec: 12
  hook_max_sec: 4.0
  forbidden_phrases: []
look:
  style: pixel       # pixel | flat
  palette: invent    # invent | assets/<картинка> | список hex
  host_share: 0.3    # доля времени ведущего в кадре
  locations: []
  numbers_on_plates: words
hero:
  kind: pixel_character   # pixel_character | none
  description: ""
  name: ""           # имя главного героя (звучит в каждой серии); пусто — планер даёт имя каждой истории
  side: left         # ведущий всегда с этой стороны доски/экрана
style_refs: []       # файлы в assets/
voice:
  engine: none       # голос финала: elevenlabs | none (финал = черновик)
  voice_id: ""
  model_id: eleven_v4
  language_code: ru
  settings:
    stability: 0.6
    similarity_boost: 0.8
    speed: 1.0
  role: спокойно и уверенно, от лица ведущего
  draft:
    engine: espeech  # espeech (ru, клон по образцу) | piper (uk)
    ref: assets/voice_ref.wav
    speaker: mykyta  # для piper: lada | mykyta | tetiana
  speakers: {{}}       # голоса персонажей: {{boss: {{pitch: -3, speed: 0.9}}, anna: {{ref: assets/anna.wav, voice_id: ...}}}}
budget_usd: 0        # потолок трат на один финал; 0 — платного нет
automation:
  ask_user: [draft]  # где ждать пользователя: plot | sheet | draft | final; [] — нигде
  debate_rounds: 2   # раунды скептика (каждый раунд — это раскадровщик и скептик заново; третий почти ничего не находил)
  review_returns: 1
  qa_tries: 2
  on_limit: decide   # ask | decide — когда раунды кончились без согласия
  paid_final: false  # true — финал ElevenLabs сам после принятого черновика
  max_paid_chars: 2000
  promo: true
promo:
  series_tag: ""
  topic_tags: []
  cover_pattern: {cover_q}
publish:             # пока не реализовано (docs/roadmap.md)
  enabled: false
  schedule: ""
"""


def create(slug: str, name: str | None = None, base_theme: str = "default", root: Path = PROJECTS) -> Path:
    slug = slugify(slug)
    pdir = root / slug
    if (pdir / MARKER).exists():
        raise FileExistsError(f"project {slug!r} already exists: {pdir}")
    for sub in SUBDIRS:
        (pdir / sub).mkdir(parents=True, exist_ok=True)
    name = " ".join((name or slug).split())      # one line: the name also sits in a YAML comment
    # JSON strings are valid YAML: a name with a colon, quotes or a # stays one string
    quoted = {"name_q": json.dumps(name, ensure_ascii=False), "cover_q": json.dumps(name + " · {title}", ensure_ascii=False)}
    (pdir / MARKER).write_text(PROJECT_TEMPLATE.format(name=name, slug=slug, created=dt.date.today().isoformat(), **quoted),
                               encoding="utf-8")
    src = LIBRARY / "themes" / f"{base_theme}.yaml"
    if not src.exists():
        raise FileNotFoundError(f"base theme {base_theme!r} not in library/themes")
    text = src.read_text(encoding="utf-8-sig")
    # a new project's style is not signed off yet, whatever the base theme says
    text = re.sub(r"^approved:.*$", 'approved: false   # стиль погоджується з користувачем під час /new_prod',
                  text, count=1, flags=re.M)
    (pdir / "theme.yaml").write_text(text, encoding="utf-8")
    return pdir


def copy_scene(pdir: Path, name: str) -> Path:
    """Start a project-only variant of a shared scene or include (`host_pixel`, `_world.js`);
    the project's copy then wins over library/scenes. Never edit library/ for one project."""
    fname = name if "." in name else f"{name}.html"
    src = LIBRARY / "scenes" / fname
    if not src.exists():
        raise FileNotFoundError(f"no shared scene file {fname!r} in library/scenes")
    dst = pdir / "scenes" / fname
    if dst.exists():
        raise FileExistsError(f"{dst} already exists")
    dst.parent.mkdir(exist_ok=True)
    shutil.copyfile(src, dst)
    return dst


def palette_from_image(path: Path | str, max_colors: int = 24) -> list[str]:
    """Colours of a palette image (swatches) or of any reference picture, most used first.
    Exact swatch images come back exactly; photos are reduced to their `max_colors` main colours."""
    from PIL import Image
    im = Image.open(path).convert("RGB")
    exact = im.getcolors(max_colors * 64)
    if exact is not None and len(exact) <= max_colors * 4:
        # a swatch strip: keep colours that cover a real area, not anti-aliased edges
        total = im.width * im.height
        big = [(n, c) for n, c in exact if n > total * 0.004]
        cols = [c for _, c in sorted(big, reverse=True)][:max_colors]
    else:
        q = im.quantize(max_colors, method=Image.Quantize.MEDIANCUT)
        pal = q.getpalette()[: max_colors * 3]
        cols = [tuple(pal[i * 3:i * 3 + 3]) for _, i in sorted(q.getcolors(), reverse=True)]
    return ["#%02x%02x%02x" % c for c in cols]


def approve(pdir: Path) -> str:
    """Sign off the project's style: theme.yaml gets `approved: "<date>"`."""
    t = pdir / "theme.yaml"
    today = dt.date.today().isoformat()
    text = t.read_text(encoding="utf-8-sig")   # a BOM before `approved:` would hide the key from the regex
    line = f'approved: "{today}"   # стиль погоджено користувачем'
    if re.search(r"^approved:", text, flags=re.M):   # not "text changed?": re-approving the same day changes nothing
        new = re.sub(r"^approved:.*$", line, text, count=1, flags=re.M)
    else:
        new = line + "\n" + text
    t.write_text(new, encoding="utf-8")
    return today
