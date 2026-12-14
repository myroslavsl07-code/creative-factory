from factory import promo_check


def _write(tmp_path, promo: str):
    ep = tmp_path / "proj" / "episodes" / "ep01"
    ep.mkdir(parents=True)
    (tmp_path / "proj" / "project.yaml").write_text(
        'language: ru\nplatforms: [tiktok]\npromo: {series_tag: "#Сериал"}\n', encoding="utf-8")
    (ep / "storyboard.yaml").write_text("id: ep01\nfacts: ['1']\nscenes: []\n", encoding="utf-8")
    (ep / "promo.md").write_text(promo, encoding="utf-8")
    return ep / "promo.md", ep / "storyboard.yaml"


GOOD = """## tiktok
### caption
Удалил соседа из чата. Утром не нашёл его квартиру.
### hashtags
#Сериал #соседи #чат
### cover
Серия 1 · Удалить
### pinned_comment
А или Б? Пиши в комментариях.

## варианты первой строки
- длинный вариант, который не проверяется и не должен попасть в комментарий никак вообще совсем
"""


def test_good_package_passes(tmp_path):
    assert promo_check.check(*_write(tmp_path, GOOD))["ok"]


def test_bad_package_is_caught(tmp_path):
    bad = GOOD.replace("#Сериал #соседи #чат", "#соседи #соседи").replace("Удалил", "#тег 5 раз удалил")
    issues = " ".join(promo_check.check(*_write(tmp_path, bad))["issues"])
    for part in ("первой строке", "повторяются", "#Сериал", "число 5"):
        assert part in issues
