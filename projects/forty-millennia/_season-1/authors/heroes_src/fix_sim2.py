"""Исправляет _sim2.js: герой, стоящий точно спиной (dir "back") или лицом (dir "front"), больше не дёргается после поворота.

Что было: пружина поворота проскакивает 180 градусов, углы груди и таза переходят через границу в разные кадры.
Корпус на эти кадры сжимается, меч, сумка и причёска прыгают на другую сторону.
Что стало: пока цель поворота ровно спина или ровно лицо, герой держит сторону, с которой пришёл.

Запуск: python fix_sim2.py путь/к/_sim2.js
Второй запуск ничего не меняет. Если файл уже другой и место не найдено, скрипт ничего не пишет и говорит, какое место искал.
"""
import sys

MARK = "const keep = (k, a, to) =>"
EDITS = [
    ("lastW = {}, vW = { R: [0, 0], L: [0, 0] }, om = 0,",
     "lastW = {}, vW = { R: [0, 0], L: [0, 0] }, side = {}, om = 0,"),
    ("      const pc = wrapA(yc + tc * F), pp = wrapA(yp + tp * F), ph = wrapA(yh + v.hy * HYW * (Math.sin(yh) < 0 ? -1 : 1)), s = pc < 0 ? -1 : 1, br =",
     "      // standing exactly with his back or his face to the viewer he keeps the side he came with: the spring swings past PI (or 0), and the figure must not be mirrored for those frames\n"
     "      const keep = (k, a, to) => { const x = wrapA(a), z = Math.abs(wrapA(to)), w = Math.abs(x), d = x < 0 ? -1 : 1, d0 = side[k] || side.c; if (d0 && d !== d0 && ((z > Math.PI - 0.05 && w > Math.PI - 0.6) || (z < 0.05 && w < 0.6))) return [w > 1.6 ? x + TAU * d0 : x, d0]; side[k] = d; return [x, d]; };\n"
     "      const [pc, s] = keep(\"c\", yc + tc * F, r.psi), pp = pc + wrapA(yp + tp * F - yc - tc * F), [ph, hs_] = keep(\"h\", yh + v.hy * HYW * (Math.sin(yh) < 0 ? -1 : 1), r.psiH), br ="),
    ("cy: Math.abs(pc) - YA0, py: pp * s - YA0,", "cy: pc * s - YA0, py: pp * s - YA0,"),
    ("const hs_ = ph < 0 ? -1 : 1, ah = Math.abs(ph), k = s * hs_;", "const ah = ph * hs_, k = s * hs_;"),
    ("return (z < 0 ? -1 : 1) * clamp(a, 0.44, 1); };", "return (z < -0.3 ? -1 : 1) * clamp(a, 0.44, 1); };"),
]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    path = sys.argv[1]
    with open(path, encoding="utf-8", newline="") as f:
        src = f.read()
    if MARK in src:
        print("уже исправлено, файл не тронут")
        return
    crlf = "\r\n" in src
    out = src.replace("\r\n", "\n")
    for old, new in EDITS:
        if out.count(old) != 1:
            sys.exit(f"место не найдено или их несколько ({out.count(old)}), файл не тронут:\n{old}")
        out = out.replace(old, new)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(out.replace("\n", "\r\n") if crlf else out)
    print("исправлено, мест:", len(EDITS))


main()
