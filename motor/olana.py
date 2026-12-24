"""Where did Church stand, and on which days does the Sun set in the painted notch? Fits the painted ridge of 'View Across the Hudson Valley at Sunset' (14 - 8 - 67) to the real Catskills from a grid of viewpoints.
The painted ridge was traced on the picture before computing anything: casos/investigacion/church_fechados_observado.json."""
import sys, pathlib, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import astronomy as A
from motor.relieve import skyline
P = np.array([(70,80),(150,73),(220,69),(330,70),(420,64),(480,62),(530,49),(560,53),(600,66),(660,72),(700,76),(735,80),(760,72),(800,62),(870,53),(905,61),(950,60),(1000,65),(1060,60),(1120,58),(1200,61),(1300,60),(1360,58)], float)
SUN = 735
def ridge(lat, lon, eye=145):
    az = np.arange(250, 312, .2); g = skyline(lat, lon, f"@{eye}", az, 45, near=9)[0]; return az, g
def fit(az, g):
    best = None
    for b in np.arange(.022, .062, .001):          # degrees per pixel
        for a in np.arange(252, 292, .2):          # azimuth of x = 0 ... the summit at x = 530 must stay inside
            z = a + b * (P[:, 0] - 70)
            if z[-1] > 311: continue
            v = np.interp(z, az, g); M = np.c_[np.ones(len(P)), -P[:, 1]]; c, r, *_ = np.linalg.lstsq(M, v, rcond=None)
            if c[1] <= 0: continue
            e = v - M @ c; s = 1 - e.var() / v.var()
            if best is None or s > best[0]: best = (s, a + b * (SUN - 70), b, c[1])
    return best
def sunset(lat, lon, date, alt):
    O = A.Observer(lat, lon, 100); y, m, d = date; t = A.Time.Make(y, m, d, 22, 0, 0); lo, hi = t, t.AddDays(.14)
    f = lambda t: A.Horizon(t, O, *(lambda e: (e.ra, e.dec))(A.Equator(A.Body.Sun, t, O, True, True)), A.Refraction.Normal)
    for _ in range(40):
        mid = lo.AddDays((hi.ut - lo.ut) / 2)
        if f(mid).altitude > alt: lo = mid
        else: hi = mid
    return f(lo).azimuth
if __name__ == "__main__":
    print("Sun, 14 Aug 1867, from Olana, 1.75 deg up: az", round(sunset(42.2178, -73.8292, (1867, 8, 14), 1.75), 1))
    for m, d in ((4, 5), (4, 10), (4, 15), (8, 24), (8, 28), (9, 1), (9, 5)): print(m, d, round(sunset(42.2178, -73.8292, (1867, m, d), 1.75), 1), end=" | ")
    print()
    R = []
    for dn in np.arange(-8, 8.1, 2):
        for de in np.arange(-3, 6.1, 3):
            la, lo = 42.2178 + dn / 111.2, -73.8292 + de / 82.4; s = fit(*ridge(la, lo)) or (-9, 0, 0, 0); z = sunset(la, lo, (1867, 8, 14), 1.75); R.append((s[0], dn, de, s[1], s[1] - z, s[2]))
    for r in sorted(R, reverse=True)[:14]: print("fit %.3f  north %+.0f km east %+.0f km  notch az %.1f  notch minus Sun %+.1f  deg/px %.3f" % r)
    print("per northing, best:"); 
    for dn in np.arange(-8, 8.1, 2): r = max(x for x in R if x[1] == dn); print("  north %+.0f: fit %.3f, notch minus Sun %+.1f" % (dn, r[0], r[4]))
