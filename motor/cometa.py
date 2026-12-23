"""Star field above a known horizon: tries every sidereal time, direction and width of view, and asks which real sky puts bright stars on the painted dots."""
import numpy as np, astronomy as A
from .estrellas import catalogue
def sky_of_date(y, m, d, vmax):
    S, V, N = catalogue(); k = V < vmax; R = A.Rotation_EQJ_EQD(A.Time.Make(y, m, d, 18, 0, 0)).rot; M = np.array(R)   # astronomy-engine: v' = sum_i rot[i][j]*v[i]
    return S[k] @ M, V[k], [n for n, q in zip(N, k) if q]
def altaz(S, lst_h, lat):
    ra, de = np.arctan2(S[:, 1], S[:, 0]), np.arcsin(S[:, 2]); H = np.radians(lst_h * 15) - ra; p = np.radians(lat); al = np.arcsin(np.sin(p) * np.sin(de) + np.cos(p) * np.cos(de) * np.cos(H)); az = np.arctan2(-np.cos(de) * np.sin(H), np.sin(de) * np.cos(p) - np.cos(de) * np.cos(H) * np.sin(p)); return np.degrees(az) % 360, np.degrees(al)
def dots_altaz(D, cx, hy, f, az0):
    """level camera pinned to the horizon line hy (flat picture plane)"""
    x, y = D[:, 0] - cx, hy - D[:, 1]; return (az0 + np.degrees(np.arctan2(x, f))) % 360, np.degrees(np.arctan2(y, np.hypot(x, f)))
def unit(az, al): az, al = np.radians(az), np.radians(al); return np.c_[np.cos(al) * np.cos(az), np.cos(al) * np.sin(az), np.sin(al)]
def scan(D, w, cx, hy, lat, ymd, tol=3.0, vmax=3.0, lsts=np.arange(0, 24, .1), azs=np.arange(0, 360, 1.5), fovs=np.arange(36, 100, 4)):
    S, V, N = sky_of_date(*ymd, vmax); out = []
    for L in lsts:
        a, h = altaz(S, L, lat); k = h > 3; U = unit(a[k], h[k]); idx = np.nonzero(k)[0]
        for fv in fovs:
            f = cx / np.tan(np.radians(fv / 2)); da, dh = dots_altaz(D, cx, hy, f, 0); P = unit(da, dh)
            for z in azs:
                c, s = np.cos(np.radians(z)), np.sin(np.radians(z)); Q = P @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); G = np.degrees(np.arccos(np.clip(Q @ U.T, -1, 1))); e = G.min(1); g = e < tol; out.append((float(g.sum() - (e[g] / tol).sum() / 2), round(float(L), 2), float(z), float(fv)))
    out.sort(reverse=True); return out, (S, V, N)
