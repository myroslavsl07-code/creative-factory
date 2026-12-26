"""beast_up: the hill has stood up: waist up, seen from below, 450 x 480 (900 x 960), transparent. Draw it anywhere: middle of the picture = middle of the beast
python p_beast_up.py [prev] | open | tent -> beast_up (eye on the forehead shut, small eyes glow), beast_up_open, beast_up_tent (the headquarters on its shoulder, same frame: draw it over beast_up)"""
from beast import *
M = next((q for q in ("open", "tent") if q in sys.argv), ""); sys.argv = [q for q in sys.argv if q != M]
S = Place("beast_up" + ("_" + M if M else ""), horizon=452, floor=322, w=450, seed=7); C = (0., 3.4, 1.2); h = up(C, 1. if M == "open" else 0., 0. if M == "open" else 4.); print("eye", [round(float(v), 1) for v in S.px(*h["eye"])])
if M == "tent":
    for o in bpy.context.scene.objects: o.is_holdout = True
    camp(S, np.array(C) + [1.72, .55, 1.62], .34, -14, (0, 10))
lights_up(S, C); S.finish(expo=1.7, contrast=1.42, cold=.45, sat=1.1, haze_k=0, fg=None, glow=.5, edge=.12, crease=0, vig=.0)
