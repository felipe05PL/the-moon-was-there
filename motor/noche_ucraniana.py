"""Witkiewicz, Ukrainian Night: are the painted dots a real sky? The tight group is fixed as the Pleiades; sidereal time, scale and vertical stretch are free. Rule in DIARIO.md, written before running."""
import numpy as np, sys
from scipy.stats import binom
from .estrellas import catalogue
W, HZ, PL = 1024, 193, (361, 50); LAT = 49.0
DOTS = np.array([(787.6,76.5),(355.3,151.8),(721.9,13.4),(15.1,98.1),(742.8,117.7),(948.9,54.8),(52.0,33.9),(488.3,60.9),(931.0,21.9),(880.2,17.2),(727.2,45.1),(258.5,172.4),(464.4,132.0),(636.0,21.2),(542.3,31.3),(144.4,6.2),(845.7,24.6),(173.8,49.6),(395.7,33.4),(752.7,62.7),(468.9,67.8),(335.2,66.2),(14.8,56.2),(505.2,53.9),(805.0,132.7),(768.2,27.5),(828.7,70.1),(886.8,71.5),(849.3,118.7),(767.3,13.3),(828.9,55.5),(599.9,90.5),(501.2,79.2),(77.4,18.0),(615.4,16.4),(858.3,15.5),(784.7,42.4),(397.9,7.9),(72.1,111.9),(671.0,76.5),(855.3,96.6)])
S, V, N = catalogue(); RA = np.degrees(np.arctan2(S[:, 1], S[:, 0])); DE = np.degrees(np.arcsin(S[:, 2]))
def hor(lst, ra, de, lat=LAT):
    h, d, p = np.radians(lst - ra), np.radians(de), np.radians(lat); alt = np.arcsin(np.sin(p) * np.sin(d) + np.cos(p) * np.cos(d) * np.cos(h)); az = np.arctan2(-np.cos(d) * np.sin(h), np.sin(d) * np.cos(p) - np.cos(d) * np.sin(p) * np.cos(h)); return np.degrees(az) % 360, np.degrees(alt)
B = V < 2.3; far = ~((abs(RA % 360 - 56.9) < 2.5) & (abs(DE - 24.1) < 2.5)); K = B & far
def best(D, tol=1.3, step=2.0, full=False):
    out = []
    for lst in np.arange(0, 360, step):
        pz, pa = hor(lst, 56.87, 24.1)
        if not 3 < pa < 45: continue
        az, alt = hor(lst, RA[K], DE[K]); da = (az - pz + 180) % 360 - 180
        for s in np.arange(5, 20.1, .5):
            k = (HZ - PL[1]) / (s * pa)
            if not .7 <= k <= 1.5: continue
            x, y = PL[0] + da * s, HZ - alt * s * k; q = (x > 4) & (x < W - 4) & (y > 4) & (y < HZ - 6)
            if q.sum() < 4: continue
            d = np.hypot((x[q][:, None] - D[None, :, 0]) / s, (y[q][:, None] - D[None, :, 1]) / s / k); m = int((d.min(1) < tol).sum()); p = min(.95, 1 - np.exp(-len(D) * np.pi * tol**2 * s * s * k / (W * HZ))); out.append((-np.log10(max(binom.sf(m - 1, int(q.sum()), p), 1e-300)), m, int(q.sum()), round(float(lst)), float(s), round(float(k), 2), round(float(pz)), round(float(pa), 1)))
    out.sort(reverse=True); return out if full else out[0][0]
if __name__ == "__main__":
    R = best(DOTS, step=1.0, full=True); print("mejores:"); [print(tuple(round(float(v), 2) for v in r)) for r in R[:8]]
    rng = np.random.default_rng(7); C = []
    for i in range(120):
        D = np.stack([rng.permutation(DOTS[:, 0]), rng.permutation(DOTS[:, 1])], 1); C.append(best(D))
    C = np.array(C); r = best(DOTS); print("real", round(r, 2), "controles: mediana", np.median(C).round(2), "p99", np.percentile(C, 99).round(2), "superan", int((C >= r).sum()), "de", len(C))
