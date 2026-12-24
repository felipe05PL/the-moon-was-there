"""Which mountain hides the Moon in Church's 'Moonrise over the Alps, Bavaria' (July /68)? Tries every valley floor around Berchtesgaden, Ramsau, Hintersee and Königssee in every direction.
The ridge was traced before: casos/investigacion/church_alpes_observado.json. No date is used here."""
import sys, json, pathlib, numpy as np
R = pathlib.Path(__file__).resolve().parents[1]
from .encaje import fit, azimuth
from .relieve import elev, skyline
O = json.load(open(R / "casos/investigacion/church_alpes_observado.json"))
if __name__ == "__main__":
    la, lo = np.meshgrid(np.arange(47.53, 47.705, .007), np.arange(12.77, 13.13, .01)); la, lo = la.ravel(), lo.ravel(); h = elev(la, lo, 13); m = (h > 440) & (h < 1150)
    P = [(round(float(a), 4), round(float(b), 4), 3) for a, b in zip(la[m], lo[m])]; print(len(P), "spots")
    B = fit(O["ridge"], P, (0, 420), (19, 60), km=25, near=.8, procs=5, step=.25)
    json.dump(B[:60], open(R / "datos/raw/church_alpes_fit.json", "w"), indent=1)
    for r in B[:25]:
        z = azimuth(r, 940) % 360; g, d, hh, h0 = skyline(r["lat"], r["lon"], 3, np.arange(z - 1.5, z + 1.6, .25), 25, near=.8); i = int(g.argmax())
        print("r2 %.3f  %.4f %.4f (%.0f m)  summit az %.1f alt %.1f, %.1f km, %.0f m | Moon az %.1f | px/deg %.1f stretch %.2f" % (r["r2"], r["lat"], r["lon"], h0 - 3, z, g[i], d[i], hh[i], azimuth(r, 815) % 360, r["px_deg"], r["stretch"]))
    # second, harder test: the wooded slope on the left must be there too
    Q = O["foreground_slope"][:3] + O["ridge"]; la, lo = np.meshgrid(np.arange(47.54, 47.68, .004), np.arange(12.85, 13.08, .006)); la, lo = la.ravel(), lo.ravel(); h = elev(la, lo, 13); m = (h > 440) & (h < 1150)
    P = [(round(float(a), 4), round(float(b), 4), 3) for a, b in zip(la[m], lo[m])]; print(len(P), "spots, slope included")
    B = fit(Q, P, (0, 420), (15, 60), km=25, near=.15, procs=5, step=.25); json.dump(B[:120], open(R / "datos/raw/church_alpes_fit2.json", "w"), indent=1)
    for r in B[:30]:
        z = azimuth(r, 940) % 360; g, d, hh, h0 = skyline(r["lat"], r["lon"], 3, np.arange(z - 1.5, z + 1.6, .25), 25, near=.15); i = int(g.argmax()); q = azimuth(r, 815) % 360; gq = float(skyline(r["lat"], r["lon"], 3, np.array([q]), 25, near=.15)[0][0])
        print("r2 %.3f  %.4f %.4f (%.0f m)  summit az %.1f alt %.1f, %.1f km, %.0f m | notch az %.1f alt %.1f | px/deg %.1f stretch %.2f" % (r["r2"], r["lat"], r["lon"], h0 - 3, z, g[i], d[i], hh[i], q, gq, r["px_deg"], r["stretch"]))
