"""James Poole, Donati's Comet: the Plough and Arcturus are painted, so the picture carries its own scale.
Fit the painted stars to the sky, read the comet's place among them, compare with its real path (JPL Horizons)."""
import numpy as np, datetime as dt
from scipy.optimize import least_squares
from .cometas import track
F = 500 / 800; P = {n: (x * F, y * F) for n, (x, y) in {'Arcturus': (202.5, 284.9), 'Alkaid': (394.1, 77.3), 'Mizar': (445.6, 52.3), 'Alioth': (473.3, 62.0), 'Megrez': (515.1, 59.6), 'Phecda': (527.0, 90.3), 'Merak': (583.5, 97.8), 'Dubhe': (608.4, 46.1)}.items()}   # centroids in the 800 px original, kept in 500 px units
S = {"Arcturus": (14.2612, 19.182), "Alkaid": (13.7923, 49.313), "Mizar": (13.3987, 54.925), "Alioth": (12.9005, 55.960), "Megrez": (12.2571, 57.033), "Phecda": (11.8972, 53.695), "Merak": (11.0307, 56.382), "Dubhe": (11.0621, 61.751)}
HEAD = (246.1 * F, 283.5 * F)
vec = lambda ra, de: np.array([np.cos(np.radians(de)) * np.cos(np.radians(ra * 15)), np.cos(np.radians(de)) * np.sin(np.radians(ra * 15)), np.sin(np.radians(de))])
def frame(ra, de, roll):
    c = vec(ra, de); e = np.cross([0, 0, 1], c); e /= np.linalg.norm(e); n = np.cross(c, e); r = np.radians(roll); return c, -(np.cos(r) * e + np.sin(r) * n), -np.sin(r) * e + np.cos(r) * n   # right on the picture = west when north is up
def project(q, V, cx=250, cy=100):
    c, x, y = frame(q[0], q[1], q[2]); z = V @ c; a = np.arccos(np.clip(z, -1, 1)); s = np.where(a > 1e-9, a / np.sin(np.maximum(a, 1e-9)), 1) * np.degrees(1) * q[3]; return np.c_[cx + s * (V @ x), cy - s * (V @ y)]
def fit(names):
    V = np.array([vec(*S[n]) for n in names]); D = np.array([P[n] for n in names], float); best = None
    for ra in (12, 13, 14, 15):
        for ro in range(-180, 180, 45):
            r = least_squares(lambda q: (project(q, V) - D).ravel(), (ra, 45, ro, 5), bounds=([-99, -90, -999, 1], [99, 90, 999, 40])); best = r if best is None or r.cost < best.cost else best
    return best.x, np.hypot(*(project(best.x, V) - D).T), names
if __name__ == "__main__":
    q, e, n = fit(list(P)); print("fit", q.round(2), "scale px/deg", round(q[3], 2)); print({a: round(b / q[3], 1) for a, b in zip(n, e)}, "deg; rms", round(float(np.sqrt((e ** 2).mean())) / q[3], 2))
    for x in track("datos/docs/hz_1858_fino.txt", 53.38, -1.47):
        p = project(q, vec(x["ra"], x["dec"])[None])[0]; d = np.hypot(*(p - HEAD)) / q[3]
        if x["ut"].hour in (18, 21) : print(f"{x['ut']:%m-%d %H:%M} comet would sit at {p.round(0)} painted {HEAD} miss {d:.1f} deg")
def night_check():
    """Independent of the comet: which clock time gives the painted tilt of the Plough and the painted height of Arcturus?"""
    import astronomy as A; from .cometas import star
    o = A.Observer(53.38, -1.47, 0); q, e, n = fit(list(P)); out = []
    for k in range(0, 40):
        t = A.Time.Make(1858, 10, 4, 18, 0, 0).AddDays(k * 10 / 1440); H = {a: star(*S[a], t, o) for a in P}
        U = lambda az, al: np.array([np.cos(np.radians(al)) * np.cos(np.radians(-az)), np.cos(np.radians(al)) * np.sin(np.radians(-az)), np.sin(np.radians(al))])
        V = np.array([U(*H[a]) for a in P]); D = np.array([P[a] for a in P], float)
        c = U(np.mean([H[a][0] for a in P]), np.mean([H[a][1] for a in P])); east = np.cross([0, 0, 1], c); east /= np.linalg.norm(east); up = np.cross(c, east); X = V @ -east; Y = V @ up; Z = np.arccos(np.clip(V @ c, -1, 1)); s = Z / np.sin(Z); a, b = np.degrees(s * X), np.degrees(s * Y)
        # best shift + scale, with a free tilt we want to be zero
        M = np.c_[a, b] - [a.mean(), b.mean()]; T = np.c_[D[:, 0], -D[:, 1]]; T = T - T.mean(0); w = (M[:, 0] + 1j * M[:, 1]); v = T[:, 0] + 1j * T[:, 1]; g = (np.conj(w) @ v) / (np.conj(w) @ w); out.append(((18 + k / 6 - 1.47 / 15) % 24, np.degrees(np.angle(g)), H["Arcturus"][1]))
    return out
def spread(n=400, seed=1):
    """how much the date moves if every painted star is off by its typical error"""
    rng = np.random.default_rng(seed); T = track("datos/docs/hz_1858_fino.txt", 53.38, -1.47); C = np.array([vec(x["ra"], x["dec"]) for x in T]); d0 = T[0]["ut"]; names = list(P); V = np.array([vec(*S[a]) for a in names]); D = np.array([P[a] for a in names], float); q0 = fit(names)[0]; R = []
    for _ in range(n):
        q = least_squares(lambda q: (project(q, V) - (D + N)).ravel(), q0).x if (N := rng.normal(0, 1.6 * q0[3], D.shape)) is not None else 0; p = project(q, C); m = np.hypot(*(p - (np.array(HEAD) + rng.normal(0, .7 * q0[3], 2))).T); i = m.argmin(); R.append((T[i]["ut"] - dt.datetime(1858, 10, 4)).total_seconds() / 86400)
    return np.percentile(R, [2.5, 16, 50, 84, 97.5])
