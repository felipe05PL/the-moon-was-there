"""Lambert Doomer, 'Staartster boven Alkmaar' (Rijksmuseum RP-T-00-341). Which evenings show what he drew?
Read from the drawing (1400 px wide): horizon y about 600; comet head (962, 545); Moon (370, 213), a waxing crescent; the tail goes up and to the right.
Loose rules, no scale needed: dark sky (Sun at least 8 degrees down, any hour of the night), comet's head above the horizon, waxing Moon less than half lit, Moon to the left of the comet and higher.
The rules were written after a first look at the ephemeris, so they are kept as loose as the drawing allows."""
import sys, pathlib, math; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from motor import horizons, cometas
import astronomy as A
LAT, LON = 52.633, 4.742; T = pathlib.Path(__file__).resolve().parents[1] / "datos/docs/hz_1681_alkmaar_fino.txt"
if not T.exists(): horizons.fetch("C/1680 V1", "1680-12-18 15:00", "1681-02-20 23:00", "20m", LAT, LON, str(T))
N = {}
for x in cometas.track(str(T), LAT, LON):
    if x["sun"][1] > -8: continue
    ph = A.MoonPhase(A.Time.Make(x["ut"].year, x["ut"].month, x["ut"].day, x["ut"].hour, x["ut"].minute, 0)); d = (x["az"] - x["moon"][0] + 180) % 360 - 180
    N.setdefault(x["ut"].date(), []).append((x["alt"] > 0 and 0 < d < 120 and x["moon"][1] > x["alt"] and ph < 180 and x["moon_lit"] < .5, x, d))
ok = {k: [v for v in L if v[0]] for k, L in N.items()}; print("evenings tried", len(N), min(N), max(N)); print("fit:", [str(k) for k, v in ok.items() if v])
for k, v in ok.items():
    if v:
        x, d = v[0][1], v[0][2]; m = 592 / (d * math.cos(math.radians((x["alt"] + x["moon"][1]) / 2))); print(k, f"{x['lmt']:.1f}h comet az {x['az']:.0f} alt {x['alt']:.1f} lean {x['lean']:+.0f} | Moon az {x['moon'][0]:.0f} alt {x['moon'][1]:.0f} lit {x['moon_lit']:.0%} | same scale: sheet {1336/m:.0f} deg wide, comet would be drawn at alt {55/m:.1f}, Moon at {387/m:.0f}")
low = [max(v[1]["alt"] for v in L) for k, L in N.items() if k.year == 1681]; print("lowest nightly maximum of the comet in 1681:", round(min(low), 1))
