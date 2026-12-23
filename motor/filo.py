"""Direction of the lit side of the Moon as the eye sees it: degrees anticlockwise from 'right'. filo.py lat lon y m d hours…  (local mean time)"""
import astronomy as A, math, sys
def sky(b, t, o):
    e = A.Equator(b, t, o, True, True); q = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal); return q.azimuth, q.altitude
def lit_side(t, o):
    (a1, h1), (a2, h2) = sky(A.Body.Moon, t, o), sky(A.Body.Sun, t, o); d = math.radians(a2 - a1); h1, h2 = map(math.radians, (h1, h2))
    return math.degrees(math.atan2(math.cos(h1) * math.sin(h2) - math.sin(h1) * math.cos(h2) * math.cos(d), math.cos(h2) * math.sin(d)))
if __name__ == "__main__":
    la, lo = map(float, sys.argv[1:3]); y, m, d = map(int, sys.argv[3:6]); o = A.Observer(la, lo, 0)
    for h in map(float, sys.argv[6:]):
        t = A.Time.Make(y, m, d, 0, 0, 0).AddDays((h - lo / 15) / 24); a, k = sky(A.Body.Moon, t, o); print(f"{h:5.2f}h az {a:.0f} alt {k:.1f} sun {sky(A.Body.Sun, t, o)[1]:.1f} lit {A.Illumination(A.Body.Moon, t).phase_fraction:.0%} side {lit_side(t, o):+.0f}°", str(t)[:16])
