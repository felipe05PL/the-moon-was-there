"""Stars drawn in the aurora plates of Bossekop and Kaafjord, 1838-39: which real stars are they, and where were they at the printed minute?
Observation first: casos/investigacion/bossekop_observado.json. python -m motor.bossekop"""
import json, pathlib, itertools, numpy as np, astronomy as A
from scipy.spatial import cKDTree
from motor import cometa_campo as K
R = pathlib.Path(__file__).resolve().parents[1]; O = json.load(open(R / "casos/investigacion/bossekop_observado.json"))["plates"]
from motor.estrellas import catalogue
S, MAG, NAME = catalogue(); S = np.asarray(S, float); MAG = np.asarray(MAG, float)          # unit vectors J2000 (proper motion is irrelevant at this accuracy)
def plane(V, c):
    """zenithal equidistant plane around the unit vector c, degrees; x = east, y = north"""
    e = np.cross([0, 0, 1.], c); e /= np.linalg.norm(e); n = np.cross(c, e); a = np.arccos(np.clip(V @ c, -1, 1)); s = np.where(a > 1e-9, a / np.sin(np.maximum(a, 1e-9)), 1) * np.degrees(1); return (V @ e) * s + 1j * (V @ n) * s
def fit(D, big, tol=.05, vb=3.3, vf=5.2, sep=(4, 40)):
    """D = drawn stars (px); the big ones are tried on every pair of bright real stars, mirror image allowed. tol is a fraction of the size of the drawn group."""
    P = np.array(D, float); z0 = P[:, 0] - 1j * P[:, 1]; size = np.abs(z0[:, None] - z0[None]).max(); bright = np.where(MAG < vb)[0]; faint = np.where(MAG < vf)[0]; out = []
    for i in bright:
        cs = S[bright] @ S[i]; near = [j for j, c in zip(bright, cs) if sep[0] < np.degrees(np.arccos(np.clip(c, -1, 1))) < sep[1]]
        for j in near:
            c = S[i] + S[j]; c /= np.linalg.norm(c); f = faint[S[faint] @ c > np.cos(np.radians(50))]; w = plane(S[f], c); T = cKDTree(np.c_[w.real, w.imag]); wi, wj = plane(S[[i, j]], c)
            for m in (1, -1):
                z = z0 if m == 1 else np.conj(z0)          # sky seen from inside: east is LEFT, so an unmirrored picture has x = -east
                z = -np.conj(z) if m == 1 else -np.conj(z)
                for a, b in itertools.permutations(big, 2):
                    if a > b and False: continue
                    k = (wi - wj) / (z[a] - z[b]); q = wi + k * (z - z[a]); d, h = T.query(np.c_[q.real, q.imag]); ok = d < tol * abs(k) * size; n = len(set(h[ok])); out.append((n, -float(d[ok].mean() / abs(k) / size), m, i, j, a, b, abs(k) * size, [NAME[f[t]] if o else None for t, o in zip(h, ok)]))
    out.sort(key=lambda x: (-x[0], -x[1])); return out
def altaz(names, iso, lat, lon):
    t = A.Time.Parse(iso); q = A.Rotation_EQJ_HOR(t, A.Observer(lat, lon, 0)); res = {}
    for n in names:
        i = list(NAME).index(n); v = A.RotateVector(q, A.Vector(*S[i], t)); s = A.HorizonFromVector(v, A.Refraction.Normal); res[n] = (round(s.lon, 1), round(s.lat, 1))
    return res
if __name__ == "__main__":
    P = O["0538"]["stars_px"]; D = [p[:2] for p in P.values()]; r = fit(D, [0, 1, 2])
    for x in r[:6]: print(x[0], "of 9, error %.3f," % -x[1], "as seen in the sky" if x[2] == 1 else "MIRROR IMAGE", "group %.1f deg wide" % x[7], dict(zip(P, x[8])))
    rng = np.random.default_rng(1); print("invented groups:", [fit(np.c_[rng.uniform(936, 1332, 9), rng.uniform(179, 693, 9)], [0, 1, 2])[0][0] for _ in range(6)])
