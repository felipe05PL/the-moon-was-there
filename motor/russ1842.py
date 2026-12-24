"""Leander Russ, "Die Sonnenfinsternis am 8. Juli 1842" (Albertina): where did he put the eclipsed Sun?

The date is in the title, so nothing is dated here. The question is whether the black Sun hangs where it really stood.
Rules fixed before the fit was run:
  * standing points: a grid over the Leopoldsberg and the Kahlenberg (the ruin, the river and the railway bridge below fit no other hill);
  * the painted horizon is fitted to open terrain data (motor/encaje.py); the direction is the mean of all fits within 0.05 of the best r2,
    its error the half spread of those fits, never less than 4 degrees;
  * check that takes no part in the fit: the railway bridge over the Danube at Floridsdorf must fall where it is painted, within 6 degrees;
  * the height uses the horizontal scale of the fit, error 4 degrees. The Sun is "in place" if both differ from the real one by less than the error.
"""
import numpy as np
from .encaje import fit, azimuth
from .medir import bearing
TOP = [(0,128),(70,125),(95,118),(200,108),(262,88),(300,105),(352,98),(400,120),(520,138),(620,125),(740,135),(780,108),(825,92),(870,122),(940,125),(1010,152),(1060,152),(1095,122),(1120,145),(1165,118)]
BOT = [(90,388),(210,418),(330,395),(520,378),(650,392),(760,375),(850,365),(960,382),(1100,405),(1165,395)]
P = [(20 + x / 2, 490 + y / 5) for x, y in TOP] + [(605 + x / 2, 490 + (y - 250) / 5) for x, y in BOT]
SUN = (594, 107); BRIDGE = [(1040, 48.2470, 16.3835), (1185, 48.2400, 16.3790)]   # painted x of its two ends; rough ends of the 1838 Nordbahn crossing
if __name__ == "__main__":
    G = [(la, lo, 3) for la in np.arange(48.270, 48.2841, .002) for lo in np.arange(16.328, 16.3521, .003)]
    R = fit(P, G, (30, 200), (8, 26), km=75, near=.6)
    for r in R[:8]: print({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()}, "Sun az", round(azimuth(r, SUN[0]), 1), "bridge", [round(azimuth(r, x) - bearing(r["lat"], r["lon"], a, b), 1) for x, a, b in BRIDGE])
    Q = [r for r in R if r["r2"] > R[0]["r2"] - .05]; a = [azimuth(r, SUN[0]) for r in Q]; h = [(r["y_level"] - SUN[1]) / r["px_deg"] for r in Q]
    print(len(Q), "fits; Sun az", np.mean(a), min(a), max(a), "alt", np.mean(h), min(h), max(h))
