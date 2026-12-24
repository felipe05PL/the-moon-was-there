"""Augustus Egg, Past and Present Nos. 2 and 3 (1858): is the painted Moon the Moon of the "Friday last" in the story?
Measured on both pictures BEFORE computing its bright limb (24 Dec 2026): lit 69-82 %, bright limb 122-126 deg clockwise from up.
Rule frozen then: lit 76 +/- 10 %, limb 124 +/- 15 deg, Moon 5 to 25 deg high, Sun below -1.
Note: the phase of 31 July 1857 (77 %) was seen once before the measurement was made with this program; the limb angle was not."""
import astronomy as A, math, datetime as dt
O = A.Observer(51.5085, -0.1225, 5)
def sky(t):
    q = []
    for b in (A.Body.Moon, A.Body.Sun):
        e = A.Equator(b, t, O, True, True); h = A.Horizon(t, O, e.ra, e.dec, A.Refraction.Normal); q.append((h.azimuth, h.altitude))
    (a, h), (b, s) = q; d, h1, h2 = (math.radians(v) for v in (b - a, h, s))
    limb = math.degrees(math.atan2(math.sin(d) * math.cos(h2), math.cos(h1) * math.sin(h2) - math.sin(h1) * math.cos(h2) * math.cos(d))) % 360
    return a, h, s, 100 * A.Illumination(A.Body.Moon, t).phase_fraction, limb
def fits(v): return abs(v[3] - 76) <= 10 and abs(v[4] - 124) <= 15 and 5 <= v[1] <= 25 and v[2] < -1
if __name__ == "__main__":
    for h in range(19 * 60 + 40, 23 * 60 + 1, 20):
        v = sky(A.Time.Make(1857, 7, 31, h // 60, h % 60, 0)); print(f"1857-07-31 {h//60}:{h%60:02d} az {v[0]:.0f} alt {v[1]:.1f} sun {v[2]:.1f} lit {v[3]:.0f}% limb {v[4]:.0f}", "FITS" if fits(v) else "")
    N = {}; fri = 0; t = A.Time.Make(1856, 5, 1, 0, 0, 0)
    for k in range(730 * 72):
        u = t.AddDays(k / 72); v = sky(u)
        if fits(v): N.setdefault(str(u.AddDays(-.5))[:10], []).append(round(v[0]))
    print(len(N), "nights of 730 fit:", {k: (min(v), max(v)) for k, v in N.items()}); print("Fridays:", [k for k in N if dt.date.fromisoformat(k).weekday() == 4])
