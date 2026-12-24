"""Comets painted among real stars. Two drawings of the Rijksmuseum.
RULES WRITTEN BEFORE LOOKING AT ANY DATE (24 Dec 2026):
 Griendt (Donati): the stars alone fix scale and tilt; a night is accepted if the comet's real place falls within 3 degrees of the painted head, or within twice the rms of the stars if that is larger.
 Schouman (1769): only the cluster read as the Pleiades and the horizon are used. Free: clock time. A morning is accepted if, with the Sun below -10 degrees and the comet above 3 degrees,
   the direction comet->Pleiades is within 20 degrees of the drawn one, the ratio (Pleiades height)/(comet height) within 35 %, and the tail within 20 degrees of the drawn one."""
import numpy as np, sys
from scipy.optimize import least_squares
from .estrellas import catalogue
def vec(ra, de): ra, de = np.radians(ra), np.radians(de); return np.stack([np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], -1)
def project(q, V, c0):
    """zenithal equidistant; q = ra, dec (deg) of the picture centre c0, roll, px per degree. East is left when north is up."""
    c = vec(q[0], q[1]); e = np.cross([0, 0, 1], c); e /= np.linalg.norm(e); n = np.cross(c, e); r = np.radians(q[2]); X = -(np.cos(r) * e + np.sin(r) * n); Y = -np.sin(r) * e + np.cos(r) * n
    a = np.arccos(np.clip(V @ c, -1, 1)); s = np.where(a > 1e-9, a / np.sin(np.maximum(a, 1e-9)), 1) * np.degrees(1) * q[3]; return np.stack([c0[0] + s * (V @ X), c0[1] - s * (V @ Y)], -1)
def solve(V, D, c0, starts):
    best = None
    for s in starts:
        r = least_squares(lambda q: (project(q, V, c0) - D).ravel(), s, x_scale=(10, 10, 20, 5)); best = r if best is None or r.cost < best.cost else best
    return best.x, np.hypot(*(project(best.x, V, c0) - D).T)
GRIENDT = dict(head=(537, 950), dots=[(770, 102), (469, 206), (484, 272), (738, 219), (763, 258), (792, 296), (827, 340), (873, 303), (938, 219), (874, 195), (113, 379), (420, 380), (523, 367), (651, 345), (632, 422), (680, 407), (571, 441), (610, 489), (976, 498), (575, 626), (174, 649), (445, 711), (354, 731), (980, 842), (776, 1025), (842, 595)])
def field(vmax=4.4, year=1858.8):
    S, V, N = catalogue(); ra = np.degrees(np.arctan2(S[:, 1], S[:, 0])) % 360; de = np.degrees(np.arcsin(S[:, 2])); k = (V < vmax) & (ra > 190) & (ra < 275) & (de > -25) & (de < 60); return ra[k], de[k], V[k], [n for n, q in zip(N, k) if q]
def search(D, c0, vmax=4.4, tol=2.0, scales=(8, 45)):
    """every pair of bright stars on every pair of the four biggest dots; keeps the similarity that explains most dots (no mirror images)"""
    ra, de, V, N = field(vmax); P = np.array(D, float); best = []; U = vec(ra, de)
    B = [i for i in range(len(V)) if V[i] < 2.9]; big = [23, 6, 24, 17, 0]
    for i in B:
        for j in B:
            if i == j: continue
            sep = np.degrees(np.arccos(np.clip(U[i] @ U[j], -1, 1)))
            for a in big:
                for b in big:
                    if a == b: continue
                    px = np.hypot(*(P[a] - P[b])) / sep
                    if not scales[0] < px < scales[1]: continue
                    m = U[i] + U[j]; m /= np.linalg.norm(m); r0 = (np.degrees(np.arctan2(m[1], m[0])) % 360, np.degrees(np.arcsin(m[2])))
                    q, _ = solve(U[[i, j]], P[[a, b]], c0, [(*r0, t, px) for t in (0, 90, 180, 270)])
                    if not scales[0] < q[3] < scales[1]: continue
                    X = project(q, U, c0); d = np.hypot(P[:, None, 0] - X[None, :, 0], P[:, None, 1] - X[None, :, 1]) / q[3]; best.append((int((d.min(1) < tol).sum()), -float(np.minimum(d.min(1), tol).mean()), N[i], N[j], a, b, q))
    best.sort(key=lambda t: t[:2], reverse=True); return best
def refine(D, q, c0, vmax=4.4, tol=3.0, n=8):
    ra, de, V, N = field(vmax); U = vec(ra, de); P = np.array(D, float)
    for _ in range(n):
        X = project(q, U, c0); d = np.hypot(P[:, None, 0] - X[None, :, 0], P[:, None, 1] - X[None, :, 1]) / q[3]; pairs = []
        for k in np.argsort(d.min(1)):
            for j in np.argsort(d[k]):
                if d[k, j] > tol: break
                if j not in [p[1] for p in pairs]: pairs.append((k, j)); break
        a = [p[0] for p in pairs]; b = [p[1] for p in pairs]; q, e = solve(U[b], P[a], c0, [q])
    return q, [(k, N[j], round(float(x / q[3]), 1)) for (k, j), x in zip(pairs, e)]
