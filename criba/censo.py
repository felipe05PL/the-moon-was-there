"""Share of Moon phases available in the real sky, for comparison with painted moons. Random instants 1500-1945, latitudes 38-60 N."""
import random, json, math, astronomy as A, collections
random.seed(7); C = {"dark": collections.Counter(), "evening": collections.Counter()}; base = A.Time.Make(1700, 1, 1, 0, 0, 0)
def b(p): d = min(p, 360 - p); return "new" if d < 8 else "crescent" if d < 72 else "half" if d < 108 else "gibbous" if d < 154 else "full"
n = 0
while n < 26000:
    t = A.Time(base.ut + random.uniform(-73000, 89000)); o = A.Observer(random.uniform(38, 60), 0, 0); s = A.Equator(A.Body.Sun, t, o, True, True); hs = A.Horizon(t, o, s.ra, s.dec, A.Refraction.Airless).altitude
    if hs > 0: n += 1; continue
    m = A.Equator(A.Body.Moon, t, o, True, True); 
    if A.Horizon(t, o, m.ra, m.dec, A.Refraction.Airless).altitude < 1: n += 1; continue
    p = b(A.MoonPhase(t)); hod = (t.ut + .5) % 1 * 24; n += 1
    if hs < -4: C["dark"][p] += 1
    if hod > 12: C["evening"][p] += 1
R = {k: {q: round(v / sum(c.values()), 3) for q, v in c.items()} for k, c in C.items()}; print(R, {k: sum(c.values()) for k, c in C.items()}); json.dump(R, open("criba/censo_real.json", "w"), indent=1)
