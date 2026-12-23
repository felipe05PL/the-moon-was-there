"""Seupel, A Comet above Strasbourg: do the dots match the stars around the comet of 1680 on some night?
Everything is measured from the comet's head, with the tail as the zero direction, so clock time and place drop out."""
import numpy as np, sys
from .estrellas import catalogue
from .horizons import rows
HEAD, END = np.array([233., 610]), np.array([1345., 175])
BIG = [(325,423),(448,277),(427,367),(327,311),(217,425),(725,215),(620,210),(648,402),(769,321),(981,217),(1133,210),(925,297),(983,370),(1094,351),(1274,334),(1219,422),(860,557),(467,555)]
S, V, N = catalogue(); K = V < 3.6; S, V = S[K], V[K]; N = [n for n, k in zip(N, K) if k]
hms = lambda t: (lambda a: (a[0] + a[1] / 60 + a[2] / 3600) * 15)([float(x) for x in t.split()])
dms = lambda t: (lambda a, s: s * (a[0] + a[1] / 60 + a[2] / 3600))([abs(float(x)) for x in t.split()], -1 if t.strip()[0] == "-" else 1)
def polar(c, pa):
    """stars -> distance from the head and angle from the tail, counted towards east (the way position angles run)"""
    c = np.asarray(c); e = np.cross([0, 0, 1], c); e /= np.linalg.norm(e); n = np.cross(c, e); d = np.degrees(np.arccos(np.clip(S @ c, -1, 1))); return d, (np.degrees(np.arctan2(S @ e, S @ n)) - pa + 180) % 360 - 180
v = np.array(BIG, float) - HEAD; R = np.hypot(*v.T); t = END - HEAD; T0 = np.degrees(np.arctan2(-t[1], t[0])); TH = (np.degrees(np.arctan2(-v[:, 1], v[:, 0])) - T0 + 180) % 360 - 180   # anticlockwise from the tail; east is anticlockwise from north on the sky
def score(c, pa, scales=np.geomspace(11, 40, 40), tilt=(-6, -3, 0, 3, 6), tol=2.0):
    d, a = polar(c, pa); best = (-9,)
    X = np.c_[d * np.cos(np.radians(a)), d * np.sin(np.radians(a))]
    for m in (1, -1):
        for q in tilt:
            A = np.radians(m * TH + q)
            for s in scales:
                P = np.c_[R / s * np.cos(A), R / s * np.sin(A)]; D = np.hypot(P[:, None, 0] - X[None, :, 0], P[:, None, 1] - X[None, :, 1]); hit = (D.min(1) < tol).sum()
                ang = np.arctan2(X[:, 1], X[:, 0]) - np.radians(q); r = d * s; px = HEAD[0] + r * np.cos(np.radians(T0) + m * ang); py = HEAD[1] - r * np.sin(np.radians(T0) + m * ang); inside = (px > 125) & (px < 1375) & (py > 170) & (py < 640) & (V < 2.6)
                seen = (D.min(0)[inside] < tol).sum(); z = hit + seen - 1.0 * (inside.sum() - seen)
                if z > best[0]: best = (z, hit, int(seen), int(inside.sum()), m, q, round(s, 1))
    return best
if __name__ == "__main__":
    J = []
    for f in ("datos/docs/horizons_1680_nov.txt", "datos/docs/horizons_1680.txt"):
        for x in rows(f):
            if not x[0].endswith("00:00") : continue
            r, de = np.radians(hms(x[3])), np.radians(dms(x[4])); J.append((x[0], np.array([np.cos(de) * np.cos(r), np.cos(de) * np.sin(r), np.sin(de)]), float(x[-3] if x[-1] == "" else x[-2])))
    print(len(J)); out = sorted([(score(c, pa), d) for d, c, pa in J], key=lambda z: -z[0][0])
    for z, d in out[:10]: print(d, z)
    rng = np.random.default_rng(3); M = []
    for _ in range(int(sys.argv[1]) if len(sys.argv) > 1 else 150):
        c = rng.normal(size=3); c /= np.linalg.norm(c); M.append(score(c, rng.uniform(0, 360))[0])
    print("azar por posición: mediana", np.median(M), "95%", np.percentile(M, 95), "máx", max(M), "n", len(M))
