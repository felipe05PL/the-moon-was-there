"""Millet, Starry Night, second and last test (stars found by program in the 1,920 px photo).
Sirius = brightest painted star. Free: scale (2.5 to 10 px per degree) and tilt (+-60). Every star brighter than 2.8 that falls in the right part of the sky must have a painted star within 1.8 degrees."""
import numpy as np
from .horizonte import S, V, N
SI = next(i for i, n in enumerate(N) if "Sirius" in n); K = (V < 2.8) & (np.degrees(np.arccos(np.clip(S @ S[SI], -1, 1))) < 60); s, v = S[K], V[K]; nm = [n.split(" HR")[0] for n, q in zip(N, K) if q]
c = S[SI]; e = np.cross([0, 0, 1], c); e /= np.linalg.norm(e); n = np.cross(c, e); z = s @ c; X0, Y0 = -(s @ e) / z, (s @ n) / z       # gnomonic, east to the left, north up
BOX = (288, 497, 2, 150)
def run(D, tol=1.8, rolls=np.arange(-60, 61, 3.0), scs=np.geomspace(2.5, 10, 36), full=False):
    A = D[0]; out = []; w = np.clip(3.4 - v, .6, 4)
    for r in np.radians(rolls):
        x, y = X0 * np.cos(r) - Y0 * np.sin(r), X0 * np.sin(r) + Y0 * np.cos(r)
        for sc in scs:
            f = sc * 57.3; X, Y = A[0] + f * x, A[1] - f * y; fr = (X > BOX[0]) & (X < BOX[1]) & (Y > BOX[2]) & (Y < BOX[3]); d = np.hypot(X[:, None] - D[:, 0], Y[:, None] - D[:, 1]).min(1) / sc; h = fr & (d < tol); t = (w[h] * (1.3 - .3 * d[h] / tol)).sum() - w[fr & ~h].sum()
            out.append((t, np.degrees(r), sc, [f"{nm[j]} {d[j]:.1f}" + ("" if h[j] else " MISS") for j in np.nonzero(fr)[0]] if full else None))
    return sorted(out, key=lambda q: -q[0])
if __name__ == "__main__":
    import sys
    R = np.load(sys.argv[1]); R = R[(R[:, 1] > BOX[0]) & (R[:, 1] < BOX[1]) & (R[:, 2] < BOX[3])][:28]; D = R[:, 1:]; print(len(D), D[0])
    b = run(D, full=True)
    for t, r, sc, L in b[:5]: print(round(t, 1), "tilt", round(r), "px/deg", round(sc, 1), "Sirius height", round(np.degrees(np.arctan((222 - D[0][1]) / sc / 57.3)), 0), L)
    g = np.random.default_rng(11); Z = []
    for _ in range(400): Q = g.uniform((BOX[0], BOX[2]), (BOX[1], BOX[3]), D.shape); Q[0] = D[0]; Z.append(run(Q)[0][0])
    print("azar mediana", round(np.median(Z), 1), "95%", round(np.percentile(Z, 95), 1), "máx", round(max(Z), 1), "p", np.mean([q >= b[0][0] for q in Z]))
