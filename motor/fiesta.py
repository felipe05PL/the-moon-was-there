"""A feast fixes the night, so only the year is open. For each year: where was the Moon when it crossed the painted direction?
fiesta.py lat lon MM-DD y0 y1 azimuth az_err  (Gregorian dates, evening of MM-DD to dawn; local mean time)"""
import astronomy as A, sys, json
from .filo import sky, lit_side
def nights(la, lo, md, y0, y1, az, err):
    m, d = map(int, md.split("-")); o = A.Observer(la, lo, 0); out = []
    for y in range(y0, y1 + 1):
        t0 = A.Time.Make(y, m, d, 0, 0, 0); el = A.MoonPhase(t0.AddDays((24 - lo / 15) / 24)); L = []
        for k in range(0, 121):
            h = 19 + k / 12; t = t0.AddDays((h - lo / 15) / 24); a, x = sky(A.Body.Moon, t, o); s = sky(A.Body.Sun, t, o)[1]
            if s < -4 and x > 0 and abs((a - az + 180) % 360 - 180) <= err: L.append((abs((a - az + 180) % 360 - 180), h % 24, round(a, 1), round(x, 1)))
        lit = A.Illumination(A.Body.Moon, t0.AddDays((24 - lo / 15) / 24)).phase_fraction
        out.append({"year": y, "elongation": round(el), "lit": round(lit * 100), "in_direction": bool(L), "from": f"{int(L[0][1]):02d}:{round(L[0][1] % 1 * 60):02d}" if L else None, "to": f"{int(L[-1][1]):02d}:{round(L[-1][1] % 1 * 60):02d}" if L else None, "best": dict(zip(("off", "hour", "az", "alt"), [round(v, 2) for v in min(L)])) if L else None})
    return out
if __name__ == "__main__":
    a = sys.argv; R = nights(float(a[1]), float(a[2]), a[3], int(a[4]), int(a[5]), float(a[6]), float(a[7]))
    for r in R: print(r["year"], f'{r["lit"]:3d} %', "waxing" if r["elongation"] < 180 else "waning", "elong", r["elongation"], "|", f'{r["from"]}–{r["to"]} alt {r["best"]["alt"]}' if r["in_direction"] else "never in that direction in the dark")
