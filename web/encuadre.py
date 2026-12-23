"""Frames each computed sky like its painting, so that any gap between the two Moons is a real one and not a matter of framing.

modes  measured  direction and height come from the painting: a gap between ring and Moon is the misfit itself
       turned    the direction is not known (or only to more than 20 degrees): the view is turned to the Moon, only height and shape compare
       fitted    neither is known: turned and scaled to the Moon, only the shape compares
       above     the Moon is outside the canvas (a reflection or its glow gives it away): the view is tilted up to show it
"""
import math, datetime as dt, astronomy as A
D = math.pi / 180; LOOSE = 20
def camera(az, alt, fov, asp):
    """Same stereographic camera as js/sky.js; returns fractions of width and height."""
    vec = lambda a, h: (math.cos(h * D) * math.sin(a * D), math.cos(h * D) * math.cos(a * D), math.sin(h * D))
    f = vec(az, alt); r = (math.cos(az * D), -math.sin(az * D), 0); u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]); k = 1 / 4 / math.tan(fov * D / 4)
    def P(a, h):
        v = vec(a, h); z, x, y = (sum(p * q for p, q in zip(v, w)) for w in (f, r, u))
        if z < -.3: return None
        s = 2 * k / (1 + z); return .5 + x * s, .5 - y * s * asp
    return P
def solve(px, py, hy, az, alt, asp, fov=None):
    """Camera that puts direction (az, alt) at (px, py) and, when hy is given, the horizon at height hy. With `fov` fixed the horizon is left free."""
    free = fov is None; F = fov or max(10, min(120, alt / max(hy - py, .02) * asp)); X = [az - (px - .5) * F, ((hy if hy is not None else py + alt * asp / F) - .5) * F / asp, F]
    def res(X):
        P = camera(*X, asp); p, h = P(az, alt), P(X[0], 0)
        if p is None or h is None: return None
        return [p[0] - px, p[1] - py] + ([h[1] - hy] if free else [])
    n = 3 if free else 2
    for _ in range(40):
        r = res(X)
        if r is None: return None
        if max(map(abs, r)) < 1e-5: break
        J = []
        for j in range(n): Y = list(X); Y[j] += 1e-3; q = res(Y); J.append([(b - a) / 1e-3 for a, b in zip(r, q)])
        M = [[J[j][i] for j in range(n)] + [-r[i]] for i in range(n)]
        for i in range(n):
            p = max(range(i, n), key=lambda t: abs(M[t][i])); M[i], M[p] = M[p], M[i]
            if abs(M[i][i]) < 1e-12: return None
            for t in range(n):
                if t != i: q = M[t][i] / M[i][i]; M[t] = [a - q * b for a, b in zip(M[t], M[i])]
        for i in range(n): X[i] += max(-15, min(15, M[i][n] / M[i][i]))
        X[2] = max(6, min(150, X[2]))
    else: return None
    return X[0] % 360, X[1], X[2]
def where(ut, lat, lon, body="moon"):
    t = A.Time.Make(ut.year, ut.month, ut.day, ut.hour, ut.minute, ut.second); o = A.Observer(lat, lon, 0); e = A.Equator({"moon": A.Body.Moon, "venus": A.Body.Venus, "sun": A.Body.Sun, "jupiter": A.Body.Jupiter}[body], t, o, True, True); h = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal); return h.azimuth, h.altitude
def parse(s): return dt.datetime.fromisoformat(s.replace("Z", "").split("+")[0])
def frame(c, asp, ut, lat, lon, body, az=None, az_err=None, alt=None, fov=None, half=0):
    """`half`: minutes that may be moved either way to find the closest moment of that night."""
    w = c.get("view") or {}; f = c.get("frame"); S = w.get("size"); T = w.get("target") or {}
    if f: px, py, hy = f.get("x"), f.get("y"), f.get("hy")
    else: px, py, hy = (T.get("x") / S[0] if S and T.get("x") is not None else None), (T.get("y") / S[1] if S and T.get("y") is not None else None), (w["horizon_y"] / S[1] if S and w.get("horizon_y") else None)
    if f and f.get("fov"): fov = f["fov"]
    if px is None: return None
    loose = az is None or (az_err or 0) > LOOSE and c["category"] != "impossible"; t0 = parse(ut); best = None
    for m in range(-int(half), int(half) + 1):
        t = t0 + dt.timedelta(minutes=m); a, h = where(t, lat, lon, body); d = 0 if alt is None else (h - alt) ** 2
        if not loose: d += (((a - az + 180) % 360 - 180) * math.cos(h * D)) ** 2
        if best is None or d < best[0] - 1e-9 or (abs(d - best[0]) < 1e-9 and abs(m) < abs(best[1])): best = (d, m, t, a, h)
    _, _, t, a, h = best; mode = "fitted" if loose and alt is None else "turned" if loose else "measured"; ta, th = (a if loose else az), (h if alt is None else alt); q = None
    if py is not None and hy is not None and hy - py > .02 and th > .3: q = solve(px, py, hy, ta, th, asp)
    if q and not 12 <= q[2] <= 115: q = None
    if not q and py is not None: q = solve(px, py, None, ta, th, asp, fov or 50)
    if not q: q = (ta - (px - .5) * (fov or 50)) % 360, ((hy or .7) - .5) * (fov or 50) / asp, fov or 50
    q = list(q); ring = [px, py]
    if py is None or py < .01:
        mode, ring = "above", None
        for _ in range(60):   # tilt up until the Moon is inside, and keep it over the same column
            p = camera(*q, asp)(a, h)
            if p[1] < .1: q[1] += .4
            q[0] = (q[0] + ((p[0] - px) * q[2] if loose else 0)) % 360
    p = camera(*q, asp)(a, h); return dict(az=round(q[0], 2), alt=round(q[1], 2), fov=round(q[2], 2), ring=ring and [round(v, 4) for v in ring], mode=mode, date=t.strftime("%Y-%m-%dT%H:%MZ"), gap=None if p is None or ring is None else [round(p[0] - px, 3), round(p[1] - py, 3)])
