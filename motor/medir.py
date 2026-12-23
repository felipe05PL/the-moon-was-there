"""Turns pixels into sky directions using landmarks that can be recognised in the picture.

measure(observer, landmarks, target, ...) fits a pinhole view (heading, scale, horizon) to
landmarks whose real position is known and returns azimuth and altitude of the Moon with errors.
Painters are not cameras: the residuals of the fit set the error, never less than `floor` degrees.
"""
from __future__ import annotations
import numpy as np
from scipy.optimize import least_squares

R = 6371000.0
def bearing(lat1, lon1, lat2, lon2):
    a, b, c, d = map(np.radians, (lat1, lon1, lat2, lon2)); y = np.sin(d - b) * np.cos(c)
    return float(np.degrees(np.arctan2(y, np.cos(a) * np.sin(c) - np.sin(a) * np.cos(c) * np.cos(d - b))) % 360)
def distance(lat1, lon1, lat2, lon2):
    a, b, c, d = map(np.radians, (lat1, lon1, lat2, lon2)); h = np.sin((c - a) / 2) ** 2 + np.cos(a) * np.cos(c) * np.sin((d - b) / 2) ** 2
    return float(2 * R * np.arcsin(np.sqrt(h)))
def elevation_angle(dist, height, eye):
    """Apparent altitude (deg) of a point `height` m above sea seen from `eye` m, with curvature and refraction k=0.13."""
    return float(np.degrees(np.arctan2(height - eye - dist ** 2 * (1 - 0.13) / (2 * R), dist)))

def measure(observer, landmarks, target, size, horizon_y=None, floor=1.0, boot=300, seed=0):
    """observer=(lat,lon,eye_m); landmarks=[{x,(y),lat,lon,(height)}]; target=(x,y); size=(w,h) in pixels."""
    la, lo, eye = observer; w, h = size; X, B, Y, E = [], [], [], []
    for m in landmarks:
        X.append(m["x"]); B.append(bearing(la, lo, m["lat"], m["lon"]))
        if m.get("y") is not None and m.get("height") is not None:
            Y.append((m["x"], m["y"])); E.append(elevation_angle(distance(la, lo, m["lat"], m["lon"]), m["height"], eye))
    X, B = np.array(X, float), np.array(B); c = float(np.degrees(np.angle(np.exp(1j * np.radians(B)).mean())))
    rel = (B - c + 180) % 360 - 180
    if len(X) < 2: raise ValueError("at least two landmarks with known bearings are needed")
    dip = 0.0293 * np.sqrt(max(eye, 0)); pts = [(None, horizon_y, -dip)] if horizon_y is not None else []
    def fit(idx):
        def res(p):
            f = np.exp(np.clip(p[1], -5, 25)); r = list(np.degrees(np.arctan((X[idx] - w / 2) / f)) + p[0] - rel[idx])
            for (x, y), e in zip(Y, E): r.append(np.degrees(np.arctan((p[2] - y) / np.hypot(f, x - w / 2))) - e)
            for _, y, e in pts: r.append(np.degrees(np.arctan((p[2] - y) / f)) - e)
            return r
        s = max(np.ptp(X[idx]), 1) / max(np.radians(np.ptp(rel[idx])), 1e-3)
        return least_squares(res, [rel[idx].mean(), np.log(s), horizon_y if horizon_y is not None else h * .7], loss="soft_l1")
    def tgt(p):
        f = np.exp(p[1]); x, y = target
        return (np.degrees(np.arctan((x - w / 2) / f)) + p[0] + c) % 360, np.degrees(np.arctan((p[2] - y) / np.hypot(f, x - w / 2)))
    r = fit(np.arange(len(X))); az, alt = tgt(r.x); rms = float(np.sqrt(np.mean(np.square(r.fun[:len(X)])))); rng = np.random.default_rng(seed); S = []
    for _ in range(boot):
        i = np.unique(rng.integers(0, len(X), len(X)))
        if len(i) < 2 or np.ptp(X[i]) < .1 * w: continue
        q = fit(i)
        if q.success: S.append(tgt(q.x))
    S = np.array(S) if len(S) > 5 else np.array([[az, alt]]); d = (S[:, 0] - az + 180) % 360 - 180
    f = float(np.exp(r.x[1])); fov = float(np.degrees(2 * np.arctan(w / 2 / f)))
    if not 5 <= fov <= 150: raise ValueError(f"the landmarks do not fix the scale (field of view {fov:.1f} deg): too close together or misidentified")
    return {"az": round(float(az), 1), "alt": round(float(alt), 1), "az_err": round(max(floor, rms, float(np.percentile(np.abs(d), 80))), 1),
            "alt_err": round(max(floor / 2, rms / 2, float(np.percentile(np.abs(S[:, 1] - alt), 80))), 1), "fit_rms_deg": round(rms, 2),
            "scale_px_per_deg": round(f * np.pi / 180, 2), "field_of_view_deg": round(float(np.degrees(2 * np.arctan(w / 2 / f))), 1),
            "residuals_deg": [round(float(v), 2) for v in r.fun[:len(X)]], "n_landmarks": len(X)}
