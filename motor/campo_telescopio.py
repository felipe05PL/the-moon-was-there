"""A comet drawn through a telescope among stars: which real stars are they, and at what hour was the comet there?
Plate-solves the drawn field against Gaia DR3 (ESA archive), allowing any rotation, scale and mirror image, then reads the time on the comet's own path (JPL Horizons).
The stars were measured on the engraving before opening any catalogue: casos/investigacion/sucesos_estampas_observado.json. python -m motor.campo_telescopio"""
import pathlib, numpy as np
from scipy.spatial import cKDTree
R = pathlib.Path(__file__).resolve().parents[1]
S = np.array([(600.8,891.4),(534.4,818.8),(870.1,357.7),(577.9,416.9),(591.0,840.6),(817.7,873.8),(746.4,794.9),(454.3,969.4),(630.9,1128.5),(333.6,1000.3),(630.6,794.4),(400.4,351.1),(538.8,403.2),(823.3,448.9),(555.2,474.0),(841.8,320.6),(548.8,610.5),(720.9,277.0),(585.7,303.9),(481.1,676.2),(606.1,601.1),(562.7,286.2),(266.3,782.1),(317.7,856.3),(580.3,586.2),(738.1,665.7),(364.1,864.5),(756.2,439.4),(796.8,501.3)])
GLOW = (745., 625.); RADIUS = 442.      # centre of the faint glow and radius of the field, in pixels
def catalogue(mag):
    """Gaia DR3 (ESA archive, public TAP service), stars brighter than G = 12.2 within 2.6 deg."""
    f = R / "datos/docs/gaia_encke.csv"; C = np.genfromtxt(f, delimiter=",", skip_header=1); return C[C[:, 2] < mag]
def plane(ra, de, ra0, de0):
    a, d, a0, d0 = map(np.radians, (ra, de, ra0, de0)); c = np.sin(d0) * np.sin(d) + np.cos(d0) * np.cos(d) * np.cos(a - a0)
    return np.degrees(np.c_[np.cos(d) * np.sin(a - a0) / c, (np.cos(d0) * np.sin(d) - np.sin(d0) * np.cos(d) * np.cos(a - a0)) / c])
def solve(X, mirror, fov, tol=.018, seeds=10):
    """X = catalogue on the plane (deg). fov = range of diameters of the field, in degrees. Returns the best similarity by votes."""
    P = (S - S.mean(0)) / RADIUS; z = P[:, 0] + 1j * (P[:, 1] if mirror else -P[:, 1]); w = X[:, 0] + 1j * X[:, 1]; T = cKDTree(X); best = []
    for i in range(seeds):
        for j in range(seeds):
            L = abs(z[i] - z[j])
            if i == j or L < .5: continue
            pr = T.query_pairs(fov[1] / 2 * L, output_type="ndarray"); d = abs(w[pr[:, 0]] - w[pr[:, 1]]); pr = pr[d > fov[0] / 2 * L]
            pr = np.r_[pr, pr[:, ::-1]]; k = (w[pr[:, 0]] - w[pr[:, 1]]) / (z[i] - z[j]); c = w[pr[:, 0]] - k * z[i]
            for u in range(0, len(k), 20000):
                K, Q = k[u:u + 20000], c[u:u + 20000]; q = K[:, None] * z + Q[:, None]; e = T.query(np.stack([q.real, q.imag], -1).reshape(-1, 2), distance_upper_bound=.03)[0].reshape(q.shape); h = e < tol * abs(K)[:, None]; n = h.sum(1)
                for t in np.argsort(-n)[:5]: best.append((int(n[t]), -float(e[t][h[t]].mean() / abs(K[t])), K[t], Q[t]))
        best = sorted(best, key=lambda x: (-x[0], -x[1]))[:40]
    return best
def pix(k, c, mirror, xy): p = (np.array(xy) - S.mean(0)) / RADIUS; return k * (p[0] + 1j * (p[1] if mirror else -p[1])) + c
def track():
    s = (R / "datos/docs/hz_encke1848.txt").read_text(); i = s.find("$$SOE"); return [(x[0].strip(), float(x[3]), float(x[4]), float(x[6])) for x in (l.split(",") for l in s[i + 6:s.find("$$EOE")].strip().splitlines())]
if __name__ == "__main__":
    H = track(); r0 = [r for r in H if r[0].startswith("1848-Sep-22 22")][0]; print("comet at", r0); ra0, de0 = r0[1], r0[2]; C = catalogue(12.2); X = plane(C[:, 0], C[:, 1], ra0, de0); print(len(C), "stars")
    for lim in (10.0, 10.8, 11.5):
        Y = X[C[:, 2] < lim]; Y = Y[np.hypot(*Y.T) < 1.6]
        for m in (False, True):
            B = solve(Y, m, (.4, 1.6))
            for n, e, k, c in B[:3]:
                g = pix(k, c, m, GLOW); print("mag<%.1f (%d) mirror %d: %d of %d stars, mean error %.3f of the radius | field %.2f deg wide, turned %.0f deg | glow %.2f deg from the comet at 22h (east %+.2f north %+.2f)" % (lim, len(Y), m, n, len(S), -e, 2 * abs(k), np.degrees(np.angle(k)), abs(g), g.real, g.imag))
