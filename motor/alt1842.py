"""Rudolf von Alt, "Die Sonnenfinsternis über Wien am 8. Juli 1842" (Wien Museum 105390): where did he stand, and is the Sun in its place?

He wrote "Wien am 8t Juli 1842" on the sheet. Rules fixed before the sky was opened:
  * five landmarks recognised by eye, with their real coordinates; standing point, direction and scale are solved together (least squares
    on a grid of the western hills), once with an even scale (panorama) and once with a flat perspective; the better one is kept;
  * direction error = 3 degrees or twice the rms of the landmarks, whichever is larger; height uses the same scale, error 4 degrees;
  * check that takes no part: the spot must be a place from which the spire stands below the horizon line, as painted (higher than the city).
"""
import numpy as np
from .medir import bearing
MARKS = [("Kahlenberg church", 125, 48.2761, 16.3345), ("Leopoldsberg church", 297, 48.2785, 16.3472), ("Devinska Kobyla", 2045, 48.1866, 16.9853),
         ("Hundsheimer Berg", 2335, 48.1319, 16.9339), ("St Stephen's spire", 2807, 48.2085, 16.3731)]
SUN = (1157, 1170); HORIZON = 1780
def solve(flat, lats=np.arange(48.19, 48.2741, .001), lons=np.arange(16.24, 16.3521, .0015)):
    x = np.array([m[1] for m in MARKS], float); out = []
    for la in lats:
        for lo in lons:
            b = np.array([bearing(la, lo, m[2], m[3]) for m in MARKS])
            if flat:
                for c in np.arange(60, 111, 1.):
                    t = np.tan(np.radians(b - c))
                    if np.abs(b - c).max() > 75: continue
                    A = np.c_[t, np.ones(5)]; p = np.linalg.lstsq(A, x, rcond=None)[0]
                    if p[0] <= 0: continue
                    q = c + np.degrees(np.arctan((x - p[1]) / p[0])); out.append((float(np.sqrt(np.mean((q - b) ** 2))), la, lo, c, p[0], p[1]))
            else:
                p = np.polyfit(x, b, 1)
                if p[0] > 0: out.append((float(np.sqrt(np.mean((np.polyval(p, x) - b) ** 2))), la, lo, p[0], p[1]))
    return sorted(out)
def sun(r):
    if len(r) == 5: return r[3] * SUN[0] + r[4], (HORIZON - SUN[1]) * r[3]
    a = np.arctan((SUN[0] - r[5]) / r[4]); return r[3] + np.degrees(a), np.degrees(np.arctan((HORIZON - SUN[1]) / r[4] * np.cos(a)))
if __name__ == "__main__":
    for flat, kw in ((False, {}), (True, dict(lats=np.arange(48.19, 48.2741, .004), lons=np.arange(16.24, 16.3521, .006)))):
        R = solve(flat, **kw); print("flat" if flat else "even", len(R))
        for r in R[:6]: print("  rms %.2f" % r[0], [round(float(v), 4) for v in r[1:]], "Sun az %.1f alt %.1f" % sun(r))
        Q = [r for r in R if r[0] < R[0][0] + .5]; s = np.array([sun(r) for r in Q]); print("  ", len(Q), "within 0.5: az", s[:, 0].min().round(1), s[:, 0].max().round(1), "alt", s[:, 1].min().round(1), s[:, 1].max().round(1), "lat", min(r[1] for r in Q), max(r[1] for r in Q), "lon", min(r[2] for r in Q), max(r[2] for r in Q))
