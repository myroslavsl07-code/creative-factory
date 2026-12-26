"""Does the picture shake? The camera of every take at 30 fps, minus its own slow movement (mean of 0.6 s), in points of the 270x480 screen.
Run (30 s, changes nothing): cd /home/user/season && PYTHONPATH=/home/user/fac STAGE2_SCENES=/home/user/season/scenes VC_CHROMIUM=$(ls /opt/pw-browsers/chromium-*/chrome-linux*/chrome | tail -1) /home/user/venv/bin/python cam_shake.py ep/s1eNN.yaml
A line = a stretch without cuts that moves to and fro. `reversals` 3 and more within a second = it shakes: give the camera there as numbers {x, y, z}. One big `jolt` without reversals is only a quick push or pan."""
import sys, json
sys.path.insert(0, "/home/user/fac")
from factory.stage2 import load, scenes_dir, Page, _page_params
JS = """({ shows, spans, fps }) => spans.map(([k, a, b]) => { const S = buildShow(shows[k].map((z) => ({ ...z }))), L = []; for (let t = a; t < b - 1e-6; t += 1 / fps) { try { const h = headsAt(S, t); L.push([+t.toFixed(3), ...h.cam, S.views.findIndex((q) => t >= q.a - 1e-6 && t < q.b)]); } catch (e) { L.push([+t.toFixed(3), 0, 0, 1, -9]); } } return L; })"""
src = sys.argv[1]; ep = load(src); fps = 30
spans = [[k, 0, sum(ep["durs"][i] for i in s["scenes"])] for k, s in enumerate(ep["shots"])]
with Page(_page_params(ep), scenes_dir(src)) as p:
    R = p.eval(JS, {"shows": [s["params"]["_parts"] for s in ep["shots"]], "spans": spans, "fps": fps}); said = p.report()
print(ep["id"], "said:", said[:6])
out = []
for k, L in enumerate(R):
    T0 = ep["shots"][k]["T"]; segs = []; cur = [L[0]]
    for a, b in zip(L, L[1:]):
        jump = b[4] != a[4] or abs(b[1] - a[1]) * b[3] > 14 or abs(b[2] - a[2]) * b[3] > 14 or abs(b[3] / a[3] - 1) > 0.07
        if jump: segs.append(cur); cur = [b]
        else: cur.append(b)
    segs.append(cur)
    for g in segs:
        n = len(g)
        if n < 8: continue
        w = 9; dev = []
        for i in range(n):
            a, b = max(0, i - w), min(n, i + w + 1); m = min(i - a, b - 1 - i); q = g[i - m:i + m + 1]; mx, my, mz = (sum(r[j] for r in q) / len(q) for j in (1, 2, 3)); z = g[i][3]
            dev.append(((g[i][1] - mx) * z, (g[i][2] - my) * z, 135 * (g[i][3] / mz - 1)))
        # reversals: how often the speed changes its sign with a step worth seeing
        def rev(j, zf):
            v = [(b[j] - a[j]) * zf(a) for a, b in zip(g, g[1:])]; ext = [g[0][j]]; s = 0; piv = g[0][j]; last = g[0][j]; cnt = []; d = 0
            for r in g[1:]:
                x = r[j]
                if d >= 0 and x > last: last = x; d = 1 if d == 0 and (last - piv) * zf(r) > 1.2 else d
                elif d <= 0 and x < last: last = x; d = -1 if d == 0 and (piv - last) * zf(r) > 1.2 else d
                elif d == 1 and (last - x) * zf(r) > 1.6: cnt.append((r[0], (last - piv) * zf(r))); piv = last; last = x; d = -1
                elif d == -1 and (x - last) * zf(r) > 1.6: cnt.append((r[0], (piv - last) * zf(r))); piv = last; last = x; d = 1
            return cnt
        rx, ry, rz = rev(1, lambda r: r[3]), rev(2, lambda r: r[3]), rev(3, lambda r: 135 / r[3])
        mxd = [max(abs(d[j]) for d in dev) for j in range(3)]
        n_ = max(len(rx), len(ry), len(rz))
        if n_ >= 2 or max(mxd) > 3.2:
            sc = [i + 1 for i in ep["shots"][k]["scenes"] if ep["starts"][i] < T0 + g[-1][0] and ep["starts"][i] + ep["durs"][i] > T0 + g[0][0]]
            print(f"  sc {sc} view {g[0][4]}  {T0 + g[0][0]:.2f}-{T0 + g[-1][0]:.2f}s z {g[0][3]:.2f}-{g[-1][3]:.2f}  reversals x{len(rx)} y{len(ry)} z{len(rz)}  jolt x{mxd[0]:.1f} y{mxd[1]:.1f} z{mxd[2]:.1f}   " + " ".join(f"{T0 + a:.2f}" for a, _ in (rx if len(rx) >= max(len(ry), len(rz)) else ry if len(ry) >= len(rz) else rz)[:8]))
