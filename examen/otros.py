"""Exam 2: other published cases, recomputed from their published inputs only."""
import sys, json, pathlib, math, datetime as dt; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import astronomy as A
from motor.cielo import *
def star(ra, de, t, la, lo):
    T = A.Time(ut(t)); o = A.Observer(la, lo, 0); r = A.Rotation_EQJ_HOR(T, o); v = A.VectorFromSphere(A.Spherical(de, ra * 15, 1), T); h = A.HorizonFromVector(A.RotateVector(r, v), A.Refraction.Normal); return h.lon, h.lat
# Starry Night over the Rhone: centre of the seven Plough stars (J2000)
P = [(11.062, 61.75), (11.031, 56.38), (11.897, 53.69), (12.257, 57.03), (12.900, 55.96), (13.399, 54.93), (13.792, 49.31)]
for d in (20, 26, 27, 28):
    out = []
    for m in range(19 * 60, 25 * 60, 2):
        t = dt.datetime(1888, 9, d) + dt.timedelta(minutes=m - 4.63 * 4); S = [star(a, b, t.isoformat(), 43.6824, 4.6303) for a, b in P]; az = math.degrees(math.atan2(sum(math.sin(math.radians(s[0])) for s in S), sum(math.cos(math.radians(s[0])) for s in S))) % 360; out.append((abs(az - 346.8), m, az, sum(s[1] for s in S) / 7))
    b = min(out); print("Rhone 1888-09-%02d Plough centre at az 346.8 at %02d:%02d LMT, mean altitude %.0f" % (d, b[1] // 60, b[1] % 60, b[3]))
# White House at Night: Venus in the west in evening twilight during the Auvers stay
N = search(Constraint(49.071, 2.171, "1890-05-20", "1890-07-28", body="venus", az=285, az_tol=25, alt=(4, 40), sun_alt=(-9, 0), step_min=3)); D = sorted({n.date for n in N}); print("White House: Venus nights", len(D), "of 70; 1890-06-16 in list:", "1890-06-16" in D, [n.lmt_start + "-" + n.lmt_end for n in N if n.date == "1890-06-16"])
# Caffi, eclipse of 8 July 1842 at Venice
t0 = A.Time(ut("1842-07-07T00:00:00")); e = A.SearchLocalSolarEclipse(t0, A.Observer(45.434, 12.339, 0)); print("Caffi: eclipse", e.kind, "peak UT", e.peak.time, "LMT +49.4 min, obscuration", round(e.obscuration, 3), "Sun alt", round(e.peak.altitude, 1))
t0 = A.Time(ut("1804-02-10T00:00:00")); e = A.SearchLocalSolarEclipse(t0, A.Observer(51.52, -0.14, 0)); print("Turner 1804: eclipse", e.kind, e.peak.time, round(e.obscuration, 3))
t0 = A.Time(ut("1518-05-01T00:00:00")); e = A.SearchLocalSolarEclipse(t0, A.Observer(41.9, 12.48, 0)); print("Raphael 1518 (8 June Julian = 18 June Greg.):", e.kind, e.peak.time, round(e.obscuration, 3))
# Canaletto, Santa Marta: Moon at az 244 alt 7; vigil 28/29 July of each year 1750-1765
for y in range(1754, 1766):
    N = search(Constraint(45.433, 12.318, f"{y}-07-28", f"{y}-07-29", body="moon", az=244, az_tol=8, alt=(3, 11), sun_alt=(-90, -4), step_min=4)); print(y, [(n.date, n.lmt_mid, round(n.illum, 2)) for n in N], end=" ")
print()
