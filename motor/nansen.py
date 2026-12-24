"""Nansen's moonlit plates in Farthest North (1897). The 22-degree ring he drew round the Moon is a ruler: it gives the Moon's height above the horizon.
Observations and the 4-degree margin were written in casos/investigacion/nansen_observado.json before running this. The Fram was locked in the ice near 78 N 139 E (diary: 77 43' N 138 8' E on 7 Nov 1893)."""
import sys, json, pathlib, astronomy as A
R = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(R))
from motor.wiener import ang
O = A.Observer(78.2, 138.5, 5); LON = 138.5
def sky(day, h):
    t = A.Time.Make(1893, 11, day, 0, 0, 0).AddDays((h - LON / 15) / 24); P = []
    for b in (A.Body.Moon, A.Body.Sun): e = A.Equator(b, t, O, True, True); q = A.Horizon(t, O, e.ra, e.dec, A.Refraction.Normal); P.append((q.azimuth, q.altitude))
    return P[0], P[1], A.Illumination(A.Body.Moon, t).phase_fraction
if __name__ == "__main__":
    H = json.load(open(R / "casos/investigacion/nansen_observado.json"))["halo_plates"]
    for k in ("VIII", "IX", "X", "XI", "XII"): p = H[k]; print(k, p["printed"], f"Moon {(p['horizon'] - p['moon'][1]) / p['ring_radius'] * 22:.1f} deg up")
    for d in range(15, 31):
        S = [(m / 60, *sky(d, m / 60)) for m in range(0, 1440, 10)]; lo = min(S, key=lambda s: s[1][1]); hi = max(S, key=lambda s: s[1][1])
        f = lambda s: f"{s[1][1]:5.1f} at {int(s[0]):02d}:{round(s[0] % 1 * 60):02d} az {s[1][0]:.0f}"
        print(f"Nov {d} lit {S[72][3]:.2f} lowest {f(lo)} | highest {f(hi)} | Sun at noon {S[72][2][1]:.0f}")
