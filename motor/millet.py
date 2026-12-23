"""Millet, Starry Night (Yale): if the brightest painted star is Sirius, does everything else follow?
Free: hour angle of Sirius and px per degree. The level horizon and the latitude of Barbizon fix the tilt and the height."""
import numpy as np
from .horizonte import altaz, S, V, N
LAT, HY, W = 48.446, 222, 500; A0 = np.array([351., 68.])
D = np.array([(351,68),(385,70),(383,90),(400,43.5),(431,42),(467,58),(483,26),(401,13),(440,10),(426,97),(476,98),(358.6,119),(346,115),(387,139),(321,129),(351,132),(319,75),(332,48),(304,70),(488,52),(363,32),(319,51),(318,101),(326,104),(292,64),(315,5),(383,13),(382,17),(403,102)], float)
SI = next(i for i, n in enumerate(N) if "Sirius" in n); RA = np.degrees(np.arctan2(S[SI, 1], S[SI, 0])) % 360
def place(H, sc, k):
    """pixel positions with Sirius on its dot; also where the real horizon would fall under it"""
    e, n, u = altaz(RA + H, LAT, S[k]); e0, n0, u0 = altaz(RA + H, LAT, S[SI][None]); az, al = np.arctan2(e, n), np.arcsin(u); a0, l0 = np.arctan2(e0, n0)[0], np.arcsin(u0)[0]
    r = np.array([np.cos(a0), -np.sin(a0), 0]); f = np.array([np.sin(a0) * np.cos(l0), np.cos(a0) * np.cos(l0), np.sin(l0)]); up = np.cross(r, f); q = np.c_[e, n, u]; z = q @ f; F = sc * 57.3
    return A0[0] + F * (q @ r) / np.where(z > .2, z, 9e9), A0[1] - F * (q @ up) / np.where(z > .2, z, 9e9), z > .2, u, A0[1] + F * np.tan(l0), np.degrees(l0)
def run(D, vmax=3.1, tol=1.8, hs=np.arange(-60, 61, 2.0), scs=np.linspace(4, 10, 31), dh=2.5, box=(288, 497, 3, 150)):
    k = V < vmax; v = V[k]; nm = [n for n, q in zip(N, k) if q]; out = []
    for H in hs:
        for sc in scs:
            X, Y, z, u, hor, alt = place(H, sc, k)
            if abs(hor - HY) > dh * sc: continue
            fr = z & (u > 0) & (X > box[0]) & (X < box[1]) & (Y > box[2]) & (Y < box[3]); d = np.hypot(X[:, None] - D[:, 0], Y[:, None] - D[:, 1]).min(1) / sc; w = np.clip(4 - v, .6, 4); h = fr & (d < tol)
            out.append(((w[h] * (1.3 - .3 * d[h] / tol)).sum() - w[fr & ~h].sum(), H, round(sc, 1), round(alt, 1), round((hor - HY) / sc, 1), [f"{nm[j].split(' HR')[0]} {d[j]:.1f}" + ("" if h[j] else " MISS") for j in np.nonzero(fr)[0]]))
    out.sort(key=lambda r: -r[0]); return out
if __name__ == "__main__":
    R = run(D)
    for r in R[:6]: print(round(r[0], 1), "H", r[1], "px/deg", r[2], "Sirius alt", r[3], "horizon off", r[4], r[5])
    g = np.random.default_rng(5); lo, hi = (290, 3), (497, 140); B = []
    for _ in range(400): Q = g.uniform(lo, hi, D.shape); Q[0] = A0; B.append(run(Q, hs=np.arange(-60, 61, 4.0), scs=np.linspace(4, 10, 16))[0][0])
    b = run(D, hs=np.arange(-60, 61, 4.0), scs=np.linspace(4, 10, 16))[0][0]; print("misma rejilla", round(b, 1), "azar mediana", round(np.median(B), 1), "95%", round(np.percentile(B, 95), 1), "máx", round(max(B), 1), "p", np.mean([x >= b for x in B]))
