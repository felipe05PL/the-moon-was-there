"""Where did the painter stand? Fits a painted mountain skyline to the real one.

You give points of the painted skyline in pixels; for every possible standing point the program computes the real horizon from open
terrain data and slides, stretches and heightens the painted line over it. Painters raise mountains, so the vertical stretch is free
between 0.7 and 3; the horizontal scale is one number for the whole picture. The result is a direction for every pixel column.
No date is involved: the fit is done before any ephemeris is opened.

    fit(points, observers, az=(lo, hi), px_deg=(lo, hi))  ->  best fits, best first
"""
from __future__ import annotations
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from .relieve import skyline
from .medir import bearing

def one(a):
    (la, lo, eye), P, (z0, z1), (s0, s1), km, near, anchor, step = a
    if anchor: ax, pla, plo, tol = anchor; ab = bearing(la, lo, pla, plo); z0, z1 = ab - 80, ab + 80
    P = np.array(P, float); x, y = P[:, 0], P[:, 1]; xm = x.mean(); az = np.arange(z0, z1, step); g = skyline(la, lo, eye, az, km, near=near)[0]; best = None
    for s in np.geomspace(s0, s1, 60):
        lo_c, hi_c = z0 + (xm - x.min()) / s, z1 - (x.max() - xm) / s - .2
        if hi_c <= lo_c: continue
        c = np.arange(lo_c, hi_c, .2)
        if anchor: c = ab + (xm - ax) / s + np.arange(-tol, tol + .01, .2)
        q = c[:, None] + (x - xm) / s; H = np.interp(q, az, g); h = H - H.mean(1, keepdims=True); v = -(y - y.mean()) / s
        k = np.clip((h * v).sum(1) / np.maximum((h * h).sum(1), 1e-9), .7, 3.0); r = ((v - k[:, None] * h) ** 2).sum(1); r2 = 1 - r / (v * v).sum(); i = int(r2.argmax())
        if best is None or r2[i] > best["r2"]: best = dict(r2=float(r2[i]), lat=la, lon=lo, eye=eye, px_deg=float(s), az_mean=float(c[i]), x_mean=float(xm), stretch=float(k[i]), y_level=float(y.mean() + s * k[i] * H[i].mean()))
    return best
def fit(points, observers, az, px_deg, km=60, near=.3, procs=6, anchor=None, step=.1):
    """anchor = (x pixel, lat, lon, tolerance in degrees): the peak painted at that x is this mountain (named in the title)."""
    J = [(tuple(o), points, az, px_deg, km, near, anchor, step) for o in observers]
    one(J[len(J) // 2])   # one spot alone first, so that the map tiles are on disk before the others start
    with ProcessPoolExecutor(procs) as ex: R = [r for r in ex.map(one, J, chunksize=4) if r]
    return sorted(R, key=lambda r: -r["r2"])
def azimuth(r, x): return r["az_mean"] + (x - r["x_mean"]) / r["px_deg"]
