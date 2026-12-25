"""Fair text comparison for «what was said» vs «what Whisper heard»: Latin is transliterated to
Cyrillic and Ukrainian/Russian letter variants are folded, so «ITER» matches «итер».
No dependencies: espeech_tts.py (own venv) imports this file too."""
from __future__ import annotations

import re

_DIGRAPHS = {"sh": "ш", "ch": "ч", "zh": "ж", "kh": "х", "ck": "к", "ph": "ф", "th": "т", "oo": "у", "ee": "и"}
_LATIN = {"a": "а", "b": "б", "c": "к", "d": "д", "e": "е", "f": "ф", "g": "г", "h": "х", "i": "и",
          "j": "дж", "k": "к", "l": "л", "m": "м", "n": "н", "o": "о", "p": "п", "q": "к", "r": "р",
          "s": "с", "t": "т", "u": "у", "v": "в", "w": "в", "x": "кс", "y": "и", "z": "з"}
_FOLD = str.maketrans({"і": "и", "ї": "и", "є": "е", "ґ": "г", "ё": "е", "э": "е", "ъ": "", "ь": "", "ʼ": "", "'": ""})

# numeral gender variants fold to one form: «двадцать две» == «22» (= «двадцать два»)
_GENDER = {"две": "два", "одна": "один", "одно": "один", "обе": "оба", "процент": "процентов", "процента": "процентов"}

_ONES = "ноль один два три четыре пять шесть семь восемь девять десять одиннадцать двенадцать тринадцать четырнадцать пятнадцать шестнадцать семнадцать восемнадцать девятнадцать".split()
_TENS = "_ _ двадцать тридцать сорок пятьдесят шестьдесят семьдесят восемьдесят девяносто".split()
_HUND = "_ сто двести триста четыреста пятьсот шестьсот семьсот восемьсот девятьсот".split()


def number_words(n: int) -> str:
    """Russian cardinal (nominative) for 0..999999: enough to compare «1957» with its spelling."""
    if n >= 1000:
        th, rest = divmod(n, 1000)
        last = th % 10 if th % 100 not in range(11, 20) else 0
        head = number_words(th).replace("один", "одна").replace("два", "две") if th % 100 not in (11, 12) else number_words(th)
        word = "тысяча" if last == 1 else "тысячи" if last in (2, 3, 4) else "тысяч"
        head = "" if th == 1 else head
        return f"{head} {word} {number_words(rest) if rest else ''}".replace("  ", " ").strip()
    h, r = divmod(n, 100)
    out = [_HUND[h]] if h else []
    if r >= 20:
        out.append(_TENS[r // 10])
        r %= 10
    if r or not out:
        out.append(_ONES[r])
    return " ".join(out)


def to_cyrillic(s: str) -> str:
    w = s.lower()
    for k, v in _DIGRAPHS.items():
        w = w.replace(k, v)
    return "".join(_LATIN.get(ch, ch) for ch in w)


def norm_words(s: str) -> list[str]:
    """Words in one alphabet, letters/digits only, variant letters folded."""
    s = s.replace("+", "")                                   # a stress mark of the voice spelling: «Я+о»
    s = re.sub(r"(?<=\d)[ \u00a0\u202f](?=\d{3}\b)", "", s)  # «40 000» (Whisper groups thousands) = 40000
    s = re.sub(r"\s*%", " процентов ", s)                    # «9%» = «девять процентов»
    s = re.sub(r"\d{1,6}", lambda m: " " + number_words(int(m.group())) + " ", s)
    s = to_cyrillic(s).translate(_FOLD)
    return [_GENDER.get(w, w) for w in re.sub(r"[^а-я0-9 ]", " ", s).split()]


def norm_letters(s: str) -> str:
    return "".join(norm_words(s))


def _lev1(a: str, b: str) -> bool:
    """True when a and b differ by at most one inserted, deleted or replaced letter."""
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    i = 0
    while i < min(len(a), len(b)) and a[i] == b[i]:
        i += 1
    if len(a) == len(b):
        return a[i + 1:] == b[i + 1:]
    s, l = (a, b) if len(a) < len(b) else (b, a)
    return s[i:] == l[i + 1:]


def same_word(a: str, b: str) -> bool:
    """Strict: equal after normalisation; words of 6+ letters may differ by one letter."""
    return a == b or (min(len(a), len(b)) >= 6 and _lev1(a, b))


LETTER_NAMES = dict(zip("ABCDEFGHIJKLMNOPQRSTUVWXYZ", (
    "эй би си ди и эф джи эйч ай джей кей эл эм эн оу пи кью ар эс ти ю ви даблъю экс уай зет").split()))


def spell_acronyms(s: str) -> str:
    """«KFC» as it is said letter by letter: «кей эф си». Whisper writes a spelled-out acronym in
    Latin capitals, while the voice was given «кей-эф-си»: without this a clean take scores as misheard."""
    import re
    return re.sub(r"\b[A-Z]{2,6}\b", lambda m: " ".join(LETTER_NAMES[c] for c in m.group()), s)


def word_score(expected: str, heard: str) -> float:
    """Word-level intelligibility 0..1: matched words in order (LCS) / the longer word list.
    An acronym heard in Latin capitals is also tried as its letter names; the better reading counts."""
    spelled = spell_acronyms(heard)
    if spelled != heard:
        return max(_word_score(expected, heard), _word_score(expected, spelled))
    return _word_score(expected, heard)


def _word_score(expected: str, heard: str) -> float:
    """Words matched in order. A word written together or apart is the same speech: «на встречу» heard
    as «навстречу», «спьяну» as «с пьяну» match (a join counts as its words of the script)."""
    e, h = norm_words(expected), norm_words(heard)
    if not e or not h:
        return 0.0
    n, m = len(e), len(h)
    # best[i][j] = (script words matched in e[:i] against h[:j], heard words that were halves of a script word
    #               minus script words that were halves of a heard word)
    best = [[(0, 0)] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = max(best[i - 1][j], best[i][j - 1])
            if same_word(e[i - 1], h[j - 1]):
                c = max(c, (best[i - 1][j - 1][0] + 1, best[i - 1][j - 1][1]))
            if i >= 2 and same_word(e[i - 2] + e[i - 1], h[j - 1]):          # two script words heard as one
                c = max(c, (best[i - 2][j - 1][0] + 2, best[i - 2][j - 1][1] - 1))
            if j >= 2 and same_word(e[i - 1], h[j - 2] + h[j - 1]):          # one script word heard as two
                c = max(c, (best[i - 1][j - 2][0] + 1, best[i - 1][j - 2][1] + 1))
            best[i][j] = c
    matched, joins = best[n][m]
    return matched / max(n, m - joins)


def word_diff(expected: str, heard: str) -> list[tuple[str, str]]:
    """Where `heard` says other words than `expected`: [(expected words, heard words)], empty when they
    match word for word (numbers as words, a near-identical long word and a word written together or apart
    count as the same). Used to check that the captions say what the voice says («Мы» vs «Вы»)."""
    import difflib
    e, h = norm_words(expected), norm_words(heard)
    out: list[tuple[str, str]] = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(a=e, b=h, autojunk=False).get_opcodes():
        if op == "equal":
            continue
        a, b = e[i1:i2], h[j1:j2]
        if len(a) == len(b) and all(same_word(x, y) for x, y in zip(a, b)):
            continue
        if a and b and same_word("".join(a), "".join(b)):   # «на встречу» / «навстречу», «из раненого» / «израненного»
            continue
        out.append((" ".join(a), " ".join(b)))
    return out
