"""Star search with a level horizon: which sidereal time and direction puts bright stars on the painted dots?
Usage: horizon_search(dots, width, horizon_y, lat). Score = bright stars on a dot minus bright stars with no dot. Compared with shuffled dots."""
import numpy as np
from .estrellas import catalogue
S, V, N = catalogue()
def altaz(lst, lat, S):
    a, l = np.radians(lst), np.radians(lat); z = np.array([np.cos(l) * np.cos(a), np.cos(l) * np.sin(a), np.sin(l)]); e = np.array([-np.sin(a), np.cos(a), 0]); n = np.cross(z, e); return S @ e, S @ n, S @ z
def search(dots, w, hy, lat, vmax=2.3, tol=2.2, lsts=np.arange(0, 360, 2.0), azs=np.arange(0, 360, 3.0), fovs=np.geomspace(35, 95, 14), top=5, extra=None):
    k = V < vmax; s, v, nm = S[k], V[k], [n for n, q in zip(N, k) if q]; D = np.array(dots, float); ytop = D[:, 1].min() - 6; A = np.radians(azs); out = []
    for L in lsts:
        e, n, u = altaz(L, lat, s); up = u > .05; e, n, u, vv = e[up], n[up], u[up], v[up]; idx = np.nonzero(up)[0]
        fwd = np.outer(np.sin(A), e) + np.outer(np.cos(A), n); rt = np.outer(np.cos(A), e) - np.outer(np.sin(A), n)          # azimuth x star
        for fv in fovs:
            f = w / 2 / np.tan(np.radians(fv / 2)); ok = fwd > .2; X = np.where(ok, w / 2 + f * rt / np.where(ok, fwd, 1), -9e3); Y = np.where(ok, hy - f * u / np.where(ok, fwd, 1), -9e3)
            fr = (X > 3) & (X < w - 3) & (Y > ytop) & (Y < hy); d = np.hypot(X[..., None] - D[:, 0], Y[..., None] - D[:, 1]).min(-1) / (f * np.pi / 180); W = np.clip(3.2 - vv, .5, 3.5); sc = ((d < tol) * fr * W * (1.3 - .3 * d / tol)).sum(1) - (fr & (d >= tol)) @ W; i = int(sc.argmax()); out.append((float(sc[i]), L, float(azs[i]), round(float(fv), 1), [f"{nm[idx[j]][:16].strip()}{'' if d[i, j] < tol else ' MISS'}" for j in np.nonzero(fr[i])[0]]))
    out.sort(key=lambda r: -r[0]); return out[:top]
def chance(dots, w, hy, lat, trials=8, seed=1, **k):
    r = np.random.default_rng(seed); D = np.array(dots, float); lo, hi = D.min(0), D.max(0); return sorted(round(search(r.uniform(lo, hi, D.shape), w, hy, lat, top=1, **k)[0][0], 1) for _ in range(trials))
