"""Blind star-field matching: which real stars make this pattern of dots?

Tries every pair of bright catalogue stars against every pair of dots and scores how many of the
remaining dots land on a real star. Also reports how often random dots score as well (false-alarm rate).
"""
from __future__ import annotations
import json, re, pathlib
import numpy as np

def catalogue():
    C = []
    for s in json.load(open(pathlib.Path(__file__).with_name("bright_stars.json"))):
        try:
            h = [float(x) for x in re.findall(r"[\d.]+", s["RA"])]; d = [float(x) for x in re.findall(r"[\d.]+", s["Dec"])]
            sg = -1 if s["Dec"].strip()[0] in "-−" else 1
            C.append((np.radians((h[0] + h[1] / 60 + h[2] / 3600) * 15), np.radians(sg * (d[0] + d[1] / 60 + d[2] / 3600)), float(s["V"]), " ".join(filter(None, [s.get("N"), s.get("B"), s.get("C"), "HR" + s["HR"]]))))
        except (KeyError, ValueError, IndexError): pass
    ra, de, v = (np.array([c[i] for c in C]) for i in range(3))
    return np.c_[np.cos(de) * np.cos(ra), np.cos(de) * np.sin(ra), np.sin(de)], v, [c[3] for c in C]

def _frame(a, c):
    y = np.cross(a, c); y = y / np.maximum(np.linalg.norm(y, axis=-1, keepdims=True), 1e-9)
    return np.stack([np.broadcast_to(a, y.shape), y, np.cross(a, y)], -1)

def solve(dots, size, fov=(15, 90), tol_deg=1.0, vmax_pair=2.6, vmax=4.0, extra=None, steps=40, top=5, mirror=False):
    """dots: [(x,y)] brightest first. extra: {name: unit vector} for planets. Returns best matches."""
    S, V, N = catalogue(); k = V < vmax; S, V, N = S[k], V[k], [N[i] for i in np.nonzero(k)[0]]
    if extra: S = np.vstack([S, *[v[None] for v in extra.values()]]); V = np.r_[V, [-2.0] * len(extra)]; N = N + list(extra)
    D = np.array(dots, float); w, h = size; b = np.nonzero(V < vmax_pair)[0]; B = S[b]; G = np.degrees(np.arccos(np.clip(B @ B.T, -1, 1))); out = []
    for fv in np.geomspace(*fov, steps):
        f = w / 2 / np.tan(np.radians(fv / 2)); c = np.c_[(D[:, 0] - w / 2) * (-1 if mirror else 1), D[:, 1] - h / 2, np.full(len(D), f)]; c /= np.linalg.norm(c, axis=1)[:, None]
        for i in range(min(4, len(D))):
            for j in range(i + 1, min(6, len(D))):
                sep = np.degrees(np.arccos(np.clip(c[i] @ c[j], -1, 1)))
                if sep < 3: continue
                p, q = np.nonzero(np.abs(G - sep) < tol_deg)
                if not len(p): continue
                Rm = np.einsum("ab,ncb->nac", _frame(c[i], c[j]), _frame(B[p], B[q])); e = np.degrees(np.arccos(np.clip((np.einsum("nab,da->ndb", Rm, c).reshape(-1, 3) @ S.T).reshape(len(p), len(D), -1).max(2), -1, 1)))
                g = e < tol_deg; sc = g.sum(1) - (e * g).sum(1) / tol_deg / 3; t = int(sc.argmax()); out.append((float(sc[t]), int(g[t].sum()), round(float(fv), 1), Rm[t], c))
    out.sort(key=lambda r: -r[0]); res = []
    for sc, n, fv, Rm, c in out[:top]:
        W = c @ Rm; cs = W @ S.T; m = cs.argmax(1); e = np.degrees(np.arccos(np.clip(cs.max(1), -1, 1)))
        res.append({"score": round(sc, 2), "matched": n, "of": len(D), "fov": fv, "stars": [N[a] if x < tol_deg else None for a, x in zip(m, e)], "err_deg": [round(float(x), 2) for x in e], "R": Rm.tolist()})
    return res

def false_alarm(dots, size, trials=30, seed=0, **k):
    """Share of random dot patterns (same number, same canvas) that score at least as well."""
    best = solve(dots, size, top=1, **k)[0]["score"]; r = np.random.default_rng(seed); D = np.array(dots, float); lo, hi = D.min(0), D.max(0)
    sc = [solve(r.uniform(lo, hi, D.shape), size, top=1, **k)[0]["score"] for _ in range(trials)]
    return {"best": best, "random_mean": round(float(np.mean(sc)), 2), "random_max": round(float(np.max(sc)), 2), "p": round((1 + sum(s >= best for s in sc)) / (1 + trials), 3)}
