"""Draws the views and FACES of the lights-on characters in the pack's exact style (80x64 cell, 1 px = 1 sprite px, the pack's palette and dark outline).
The pack has ONE view (three-quarter, facing right) and its faces grin; this script draws:
  <who>_v<x>.png : the sheet of drawn views, 2 frames x rows  front 0 | front_talk 1 | back 2 | profile 3 | back_arm 4   (talk: front_talk frame 0 = mouth open / 1 = shut; profile frame 0 shut / 1 open)
  <who>_w<x>.png : the pack's own sheet (rows idle 0, walk 1, run 2, ... same layout) with the HEAD of idle / walk / run redrawn (profile face, no grin) on the pack's body
  <x> = expression: "" tense (default) | "c" calm | "s" scared.   Layer files <who>_v_<layer>.png of the tense set are kept (skin, pants, shirt, boots, hair, like the pack).
Faces: a proportional head, eyes with a white and a dark pupil (2x1; 2x2 when scared), brows that show worry, a short straight nose (one pixel in profile), a straight mouth / a small open one; normal skin, no rouge, no white mask.
Letters = palette roles; lower-case are face features: e eye white, p pupil, b brow, m mouth line, l lip (soft end), o open mouth, n nose shade.
Run:  .venv/Scripts/python projects/lights-on/assets/sprites/make_views.py
"""
from PIL import Image
from pathlib import Path
import sys
HERE = Path(__file__).parent
PACK = Path("C:/Users/user/Desktop/CV/GandalfHardcore FREE Character Asset Pack (1)/GandalfHardcore Character Asset Pack")
def hx(s): return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) + (255,)
def pad(s, n=20): return (s + "." * n)[:n]
def mir(half): h = pad(half, 10); return h + h[::-1]
def G(*rows):
    for r in rows: assert len(r) == 20, (len(r), r)
    return list(rows)
def C(w, n=12):
    assert len(w) == n, (len(w), w); return "." * 4 + w + "." * (20 - 4 - n)

FEAT = {"e": "skin", "p": "skin", "m": "skin", "l": "skin", "o": "skin", "n": "skin", "b": "hair"}
GROUP = {**{c: "skin" for c in "ADEFGJW"}, **{c: "pants" for c in "PQRS"}, **{c: "shirt" for c in "KLMNO"}, **{c: "hair" for c in "BCHIX"}, **FEAT}
PAL = {
 "artem": dict(A="#13131c", D="#cc8b7e", E="#f4cfa9", F="#e9b5a3", G="#8e5252", J="#ffffff", W="#4a1c1c", B="#402d20", C="#2c221d", H="#27130f", I="#593b1f", X="#6a4a2c",
               K="#cf5a00", L="#e5dad1", M="#a38982", N="#bfb0a8", O="#614b44", P="#258fae", Q="#0d2257", R="#2a70b0", S="#194893",
               e="#e8e2dc", p="#1b1218", b="#2c221d", m="#8e5252", l="#b97468", o="#3a1414", n="#d9a085"),
 "clerk": dict(A="#13131c", D="#875548", E="#af6a49", F="#9a5c49", G="#533833", J="#ffffff", W="#2a1010", B="#232220", C="#171514", H="#0a0b08", I="#34322f", X="#46423e",
               K="#43207a", L="#e5dad1", M="#a38982", N="#bfb0a8", O="#614b44", P="#b92a3b", Q="#330f1f", R="#912b2e", S="#5e2027",
               e="#e8e2dc", p="#0a0808", b="#0f0e0d", m="#3a2220", l="#6e4034", o="#1e0c0c", n="#7a4a3a"),
}
FILES = {
 "artem": dict(skin="Character skin colors/Male Skin2.png", pants="Male Clothing/Blue Pants.png", shirt="Male Clothing/Shirt v2.png", boots="Male Clothing/Boots.png", hair="Male Hair/Male Hair1.png"),
 "clerk": dict(skin="Character skin colors/Male Skin4.png", pants="Male Clothing/Pants.png", shirt="Male Clothing/Purple Shirt v2.png", boots="Male Clothing/Shoes.png", hair="Male Hair/Male Hair5.png"),
}
LAYERS = ["skin", "pants", "shirt", "boots", "hair"]
ORDER = {"artem": LAYERS, "clerk": LAYERS, "taya": ["skin", "shirt", "pants", "boots", "hair"]}
GROUPS = {"artem": GROUP, "clerk": GROUP}
EXPR = {"": "tense", "c": "calm", "s": "scared"}

# ---------------------------------------------------------------- MALE heads: plain skin faces, the features are put on by face_*()
FRONT_HEAD = G(
 "........AAA.........", "......AAABBBAAA.....", ".....AABBBBBBBAA....",
 C("ABBBBICBBBBA"), C("ABIBBBBBBBCA"), C("ABBBBBBCCBBA"), C("ABBBBBBBBBBA"), C("ABBEEEEEEBBA"),
 C("ABEEEEEEEEBA"), C("AFEEEEEEEEFA"), C("AFEEEEEEEEFA"), C("AFEEEEEEEEFA"), ".....ADEEEEEEDA.....", ".......AGGGGA.......")
BACK_HEAD = G(
 "........AAAA........", ".....AAABBBAAA......", ".....AABBBBBBBAA....",
 C("ABBBBICBBBBA"), C("ABBBBCBBBBBA"), C("ABBBCBBBBCBA"), C("ABBBBBBBBBBA"), C("ABBBBBBCCBBA"), C("ABBBBBBBBBBA"),
 C("AFBBBBBBBBFA"), C("AFBBBBCBBBFA"), ".....ABBBBBBBBA.....", "......ABBBCBBBA.....", ".......ADDDDA.......")
# profile facing RIGHT: face edge at col 17, a one-pixel nose at col 17 (row 28), no beak
PROFILE_HEAD = G(
 "........AAA.........", "......AAABBBAA......", ".....ABBBBBBBBA.....", "....ABBCBBBBBBBA....", "....ABBBBCBBBBBBA...", "....ABBBBBBBBBBBBA..", "....ABBBBBBBBBBBBA..",
 "....ABBBBBBBBEEEEA..", "....ABBBBBBBEEEEEA..", "....ABBBFFEEEEEEEA..", "....ABBBFFEEEEEEEEA.", "....ABBBFFEEEEEEEA..",
 "....ABBBBDEEEEEEEA..", ".....ABBDDEEEEEEA...")
TORSO_FRONT = [mir(h) for h in [
 ".....AAAGG", "....ALLKDG", "...ALLLLKE", "..ALLLLLLK", "..ALLLLLLL", "..ALLMNLLL", "..ALLMNLLL", "..ANLMNLLL", "..ANLMNLLL", "..ANLMLLLL",
 "..AKKMLLLL", ".AEEEAMLLL", ".AEEFAMLLL", ".ADEEAMLLL", "..AADAMNLL", "....AAMMNN", ".....APPPR", ".....APPRR"]]
TORSO_BACK = list(TORSO_FRONT)
TORSO_BACK[0] = mir(".....AAADD"); TORSO_BACK[1] = mir("....ALLKKK"); TORSO_BACK[2] = mir("...ALLLLLL"); TORSO_BACK[3] = mir("..ALLLLLLL")

# ---------------------------------------------------------------- TAYA
PAL["taya"] = dict(F="#13131c", H="#2c0c0f", B="#67191e", C="#852820", I="#a83a2c", E="#f3d0c4", D="#dea99f", Q="#f6dccf", G="#b86a6a", Y="#27130f", Z="#e65656", J="#f1868e", W="#5a1c1c",
                   N="#e5dad1", P="#bfb0a8", S="#a38982", R="#614b44", L="#1f7021", M="#3b8f2e", O="#60a63f", T="#124d17",
                   e="#efe8e2", p="#2a1612", b="#67191e", m="#a8605c", l="#c98378", o="#4a1616", n="#d9a99b")
FILES["taya"] = dict(skin="Character skin colors/Female Skin1.png", pants="Female Clothing/Skirt.png", shirt="Female Clothing/Green Corset v2.png", boots="Female Clothing/Boots.png", hair="Female Hair/Female Hair3.png")
GROUPS["taya"] = {**{c: "skin" for c in "FEDQGYZJW"}, **{c: "hair" for c in "HBCI"}, **{c: "shirt" for c in "LMOT"}, **{c: "pants" for c in "NPSR"}, **FEAT}
TAYA_FRONT = G(
 "......HHHHHHHH......", ".....HBBCCCCBBH.....", C("HBCCCBBCCCBH"), C("HBCCBEEBCCBH"), C("HBCEEEEEECBH"), C("HCEEEEEEEECH"), C("HCEEEEEEEECH"),
 C("HCEEEEEEEECH"), C("HCEEEEEEEECH"), C("HCEEEEEEEECH"), C("HCEEEEEEEECH"), ".....HCEEEEEECH.....", ".....HBCGDDGCBH.....")
TAYA_FRONT_STRAND = {33: "....HCB..........BC.", 34: "....HCB..........BC.", 35: "....HBC..........CB.", 36: ".....HC..........CH.", 37: ".....HH..........HH."}
TAYA_BACK_HEAD = G(
 "......HHHHHHHH......", ".....HBBCCCCBBH.....", C("HBCCCCCCCCBH"), C("HBCCCBCCCCBH"), C("HBCBCCCCBCCH"), C("HBCCCCBCCCBH"), C("HBCCCCCCCCBH"),
 C("HBCCBCCCCCBH"), C("HBCCCCCBCCBH"), C("HBCCCBCCCCBH"), ".....HBCCCCCCBH.....", ".....HBCCBCCCBH.....", ".....HBCCCCCCBH.....")
TAYA_BACK_TORSO = [mir(h) for h in [
 "....FNPHBC", "...FNNPHBC", "...FMOLHBC", "...FOMLHBC", "...FOMLHBC", "...FMLTHBC", "...FEDFLHB", "...FEDFLHB", "...FHDFLHB", "...FHDFMHB", "...FEDFLHB", "...FEEFLLH",
 "...FEDFLLL", "...FFEFSNN", "...FFFSNPN", "..FPSRNPNN", "..FNSRPNNS"]]
TAYA_PROFILE = G(
 "......HHHHHHH.......", ".....HBBCCCCCBH.....", "....HBCCBCCCCCBH....", "....HBCBCCCCCCCBH...", "....HBCCCCCCCCCCBH..", "....HBCCCCCCCCEEEH..", "....HBCCCCCCCEEEEH..",
 "....HBCCCCCCEEEEEH..", "....HBCCCCCEEEEEEEH.", "....HBCCCCEEEEEEEH..", "....HBCCCDEEEEEEEH..", ".....HBCCDEEEEEEH...", "....HBCCCHGDDGH.....")
TAYA_PROFILE_HAIR = {33: "...HBCCCH...........", 34: "...HBCCBH...........", 35: "...HBCCBH...........", 36: "...HBCBH............", 37: "....HBCH............", 38: ".....HBH............"}

# ---------------------------------------------------------------- FACE FEATURES (columns of the 20-col grid, rows absolute); a face is calm | tense | scared
def put(rows, h0, y, c, ch):
    i = y - h0
    if 0 <= i < len(rows) and rows[i][c] != "." : rows[i] = rows[i][:c] + ch + rows[i][c + 1:]
def face_front(rows, h0, expr, open_, mr):  # mr = mouth row (artem 29, taya 30)
    P = lambda y, c, ch: put(rows, h0, y, c, ch)
    scared = expr == "scared"
    for (a, b_) in ((7, 8), (12, 11)):  # left eye: white outside, pupil inside; right mirrored
        P(27, a, "e"); P(27, b_, "p")
        if scared: P(28, a, "e"); P(28, b_, "e")
    brows = {"calm": [(7, 26), (8, 26), (11, 26), (12, 26)], "tense": [(7, 26), (8, 25), (11, 25), (12, 26)], "scared": [(7, 25), (8, 25), (11, 25), (12, 25), (7, 26), (12, 26)]}[expr]
    for c, y in brows: P(y, c, "b")
    P(mr - 1, 9, "n"); P(mr - 1, 10, "n")  # a short straight nose: two soft shade pixels
    if open_ or scared:
        P(mr, 8, "l"); P(mr, 9, "o"); P(mr, 10, "o"); P(mr, 11, "l")
        if scared: P(mr + 1, 9, "o"); P(mr + 1, 10, "o")
    elif expr == "calm": P(mr, 8, "l"); P(mr, 9, "m"); P(mr, 10, "m"); P(mr, 11, "l")
    else:
        for c in (8, 9, 10, 11): P(mr, c, "m")
def face_profile(rows, h0, expr, open_):
    P = lambda y, c, ch: put(rows, h0, y, c, ch)
    scared = expr == "scared"
    P(27, 14, "e"); P(27, 15, "p"); P(28, 14, "e"); P(28, 15, "p")  # a 2x2 eye: white behind, a dark pupil at the front (open, never a slit)
    brow = {"calm": [(13, 26), (14, 26), (15, 26)], "tense": [(13, 26), (14, 26), (15, 25)], "scared": [(13, 26), (14, 25), (15, 25)]}[expr]
    for c, y in brow: P(y, c, "b")
    P(16, 29, "n")  # under the nose
    if open_ or scared:
        P(30, 15, "o"); P(30, 16, "o")
        if scared: P(31, 15, "o")
    elif expr == "calm": P(30, 15, "m"); P(30, 16, "l")
    else: P(30, 14, "l"); P(30, 15, "m"); P(30, 16, "m")

def shade_right(rows):
    dk = {"L": "N", "N": "M", "M": "O", "E": "F", "F": "D"}; out = []
    for r in rows:
        r = list(r); idx = [i for i, c in enumerate(r) if c not in ".A"]
        for i in idx[-2:]:
            if i > 10: r[i] = dk.get(r[i], r[i])
        out.append("".join(r))
    return out
def no_right_arm(rows, top=36):
    return [(r[:14] + "A" + "." * 5) if top <= k + 32 <= 47 else r for k, r in enumerate(rows)]

def blank(): return {L: Image.new("RGBA", (80, 64), (0, 0, 0, 0)) for L in LAYERS}
def draw_rows(img, who, rows, shift=0, colmax=None):
    pal = {k: hx(v) for k, v in PAL[who].items()}; grp = GROUPS[who]
    for y, r in sorted(rows.items()):
        assert len(r) == 20, (y, r)
        for i, c in enumerate(r):
            if c == "." or (colmax is not None and y in colmax and i > colmax[y]): continue
            x = 30 + i + shift; L = grp[c]
            for LL in LAYERS:
                if LL != L: img[LL].putpixel((x, y), (0, 0, 0, 0))
            img[L].putpixel((x, y), pal[c])

def render(who, pose, frame, expr):
    taya = who == "taya"; img = blank()
    base = {L: Image.open(PACK / FILES[who][L]).convert("RGBA").crop((0, 0, 80, 64)) for L in LAYERS}
    cut = (50 if pose in ("back", "back_arm") else 33) if taya else (32 if pose == "profile" else 50)
    for L in LAYERS:
        for y in range(cut, 64):
            for x in range(80): img[L].putpixel((x, y), base[L].getpixel((x, y)))
    open_ = (pose == "front_talk" and frame == 0) or (pose == "profile" and frame == 1)
    h0 = 20 if taya else 18; rows = {}; sh = 0 if (taya or pose == "profile") else -1
    bob = 1 if (frame == 1 and pose in ("front", "back", "back_arm")) else 0
    if pose in ("front", "front_talk"):
        head = list(TAYA_FRONT if taya else FRONT_HEAD); face_front(head, h0, expr, open_, 30 if taya else 29)
    elif pose in ("back", "back_arm"): head = list(TAYA_BACK_HEAD if taya else BACK_HEAD)
    else:
        head = list(TAYA_PROFILE if taya else PROFILE_HEAD); face_profile(head, h0, expr, open_)
    for k, r in enumerate(head): rows[h0 + k + bob] = r
    if taya:
        if pose in ("front", "front_talk"): rows.update(TAYA_FRONT_STRAND)
        elif pose in ("back", "back_arm"):
            for k, r in enumerate(TAYA_BACK_TORSO): rows[33 + k] = r
        else: rows.update(TAYA_PROFILE_HAIR)
    else:
        torso = shade_right(TORSO_BACK if pose in ("back", "back_arm") else TORSO_FRONT)
        if pose == "back_arm": torso = no_right_arm(torso)
        if pose != "profile":
            for k, r in enumerate(torso): rows[32 + k] = r
    draw_rows(img, who, rows, sh)
    return img

POSES = [("front", 2), ("front_talk", 2), ("back", 2), ("profile", 2), ("back_arm", 2)]
def composite(who, sheets):
    out = sheets[ORDER[who][0]].copy()
    for L in ORDER[who][1:]: out.alpha_composite(sheets[L])
    return out
def build_views(who, expr):
    sheets = {L: Image.new("RGBA", (160, 64 * len(POSES)), (0, 0, 0, 0)) for L in LAYERS}
    for r, (pose, n) in enumerate(POSES):
        for f in range(n):
            im = render(who, pose, f, expr)
            for L in LAYERS: sheets[L].paste(im[L], (f * 80, r * 64))
    return sheets

# the pack's own idle / walk / run frames with the head redrawn (profile, facing right: the stage flips it when she faces left)
BASE_ROWS = [(0, 5), (1, 8), (2, 8)]
def build_walk(who, expr):
    taya = who == "taya"; full = {L: Image.open(PACK / FILES[who][L]).convert("RGBA") for L in LAYERS}
    comp = composite(who, full); h0 = 20 if taya else 18
    for (r, n) in BASE_ROWS:
        for k in range(n):
            ox, oy = k * 80, r * 64; cell = comp.crop((ox, oy, ox + 80, oy + 64)); ys = [y for y in range(64) for x in range(80) if cell.getpixel((x, y))[3] > 0]
            yt = min(ys); dy = yt - (20 if taya else 19)  # the pack's hair top row = my hair top row (artem 19, taya 20); my row 18 is a tuft above it
            img = {L: full[L].crop((ox, oy, ox + 80, oy + 64)) for L in LAYERS}
            last = yt + 12
            for L in LAYERS:
                for y in range(yt, last + 1):
                    for x in range(80):
                        if taya and y >= yt + 11 and x > 44: continue  # keep the pack's braid below the chin
                        img[L].putpixel((x, y), (0, 0, 0, 0))
            head = list(TAYA_PROFILE if taya else PROFILE_HEAD); face_profile(head, h0, expr, False)
            rows = {}
            for i, rr in enumerate(head):
                y = h0 + i + dy
                if y < 0: continue
                rows[y] = rr
            colmax = {y: 14 for y in rows if taya and y >= yt + 11}
            draw_rows(img, who, rows, 0, colmax)
            for L in LAYERS: full[L].paste(img[L], (ox, oy))
    return composite(who, full)

if __name__ == "__main__":
    for who in (sys.argv[1:] or ["artem", "clerk", "taya"]):
        for sfx, expr in EXPR.items():
            sh = build_views(who, expr); comp = composite(who, sh); comp.save(HERE / f"{who}_v{sfx}.png")
            if sfx == "":
                for L in LAYERS: sh[L].save(HERE / f"{who}_v_{L}.png")
                comp.save(HERE / f"{who}_v_preview.png")
            build_walk(who, expr).save(HERE / f"{who}_w{sfx}.png")
        print("wrote", who)
