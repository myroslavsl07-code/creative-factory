"""beast_lie: the hill beast lies on the glade, chin on the mud: a hill with bushes until you see the face. Same camera as glade: draw it at 0, 0 between glade and glade_mid
python p_beast_lie.py [prev] | half | open -> beast_lie, beast_lie_half, beast_lie_open (the eye on the forehead; ice, red pupil)"""
from beast import *
M = next((q for q in ("half", "open") if q in sys.argv), ""); sys.argv = [q for q in sys.argv if q != M]
S = Place("beast_lie" + ("_" + M if M else ""), horizon=200, floor=322, seed=7); h = lie({"": 0., "half": .45, "open": 1.}[M]); print("eye", [round(float(v), 1) for v in S.px(*h["eye"])])
lights(S); S.finish(expo=1.85, contrast=1.42, cold=.45, sat=1.1, haze="#3a55c4", haze_from=10, haze_len=16, haze_k=.7, fg=None, glow=.45, edge=.15, crease=0, vig=.0)
