"""Alfred Waud, From Maryland Heights at Sunrise (1862). Where is the river gap from each point of the crest, and on which mornings does the Sun stand over it?
Fog fills the valley, so the two dark hills are the crests of South Mountain (left) and Short Hill (right), and the gap is where the crest dips under the fog.
Measured on the sheet before computing (px of the 1024 px file): left hill visible from x=17 to 384, right hill from x=503 to 1003 (top near x=870), Sun x=402, fog line y=283, Sun y=218."""
import sys, math, pathlib, numpy as np, astronomy as A
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from motor.relieve import elev
AZ = np.arange(60, 160, .5); KM = np.arange(1.5, 7.5, .06); PTS = [(39.3262, -77.7262), (39.3280, -77.7245), (39.3300, -77.7232), (39.3325, -77.7215), (39.3350, -77.7200), (39.3375, -77.7188), (39.3400, -77.7180)]; XL, XR, XS, XT = 384, 503, 402, 870
def crest(la, lo):
    """highest ground between 1.5 and 7.5 km in each direction, as an angle from the eye and in metres"""
    h0 = float(elev(la, lo, 13)[0]) + 2; a = np.radians(AZ)[:, None]; La = la + KM * np.cos(a) / 111.2; Lo = lo + KM * np.sin(a) / (111.2 * math.cos(math.radians(la))); E = elev(La.ravel(), Lo.ravel(), 13).reshape(La.shape)
    ang = np.degrees(np.arctan2(E - h0 - KM ** 2 * 1e6 * .87 / (2 * 6371e3), KM * 1000)); j = ang.argmax(1); return h0, ang.max(1), E[np.arange(len(AZ)), j], E.max(1), KM[j]
def sunrise(target, h, year=1862, O=A.Observer(39.33, -77.722, 300)):
    out = []
    for d in range(365):
        t0 = A.Time.Make(year, 1, 1, 10, 0, 0).AddDays(d); lo, hi = 0.0, .2
        def f(x):
            t = t0.AddDays(x); e = A.Equator(A.Body.Sun, t, O, True, True); return A.Horizon(t, O, e.ra, e.dec, A.Refraction.Normal)
        for _ in range(26):
            m = (lo + hi) / 2
            if f(m).altitude < h: lo = m
            else: hi = m
        out.append((str(t0)[:10], round(f(hi).azimuth, 2)))
    return out
if __name__ == "__main__":
    for la, lo in PTS:
        h0, ang, e, emax, km = crest(la, lo); print(f"\n{la} {lo} eye {h0:.0f} m"); print(" ".join(f"{int(a)}:{int(m)}/{q:.1f}" for a, m, q in zip(AZ[::6], emax[::6], ang[::6])))
