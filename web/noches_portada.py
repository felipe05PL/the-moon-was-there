"""Where the real Moon stood on every night of the opening slider -> web/hero_nights.json, so the page needs no astronomy library. Usage: .venv/bin/python web/noches_portada.py"""
import json, math, pathlib, datetime as dt, astronomy as A
R = pathlib.Path(__file__).resolve().parent; h = json.load(open(R / "hero.json")); o = A.Observer(h["lat"], h["lon"], 0); lmt = dt.timedelta(days=h["lon"] / 360)
def pos(t, b=A.Body.Moon):
    m = A.Time.Make(t.year, t.month, t.day, t.hour, t.minute, t.second); e = A.Equator(b, m, o, True, True); z = A.Horizon(m, o, e.ra, e.dec, A.Refraction.Normal); return z.azimuth, z.altitude, m
out = []; d0 = dt.date.fromisoformat(h["start"])
for n in range(h["nights"] + 1):
    a = dt.datetime.combine(d0 + dt.timedelta(n), dt.time(12)) - lmt; p = None; r = None
    for i in range(145):
        t = a + dt.timedelta(minutes=10 * i); q = pos(t)[1]
        if p is not None and p < h["alt0"] <= q:
            t = t - dt.timedelta(minutes=10 * (q - h["alt0"]) / (q - p)); az, _, m = pos(t); ph = A.MoonPhase(m); sun = pos(t, A.Body.Sun)[1]; d = (az - h["az0"] + 540) % 360 - 180
            r = [(t + lmt + dt.timedelta(seconds=30)).strftime("%H:%M"), round(d, 1), round((1 - math.cos(math.radians(ph))) * 50), int(sun <= h["sunmax"]), int(abs(d) <= h["tol"] and abs((ph - h["phase"] + 540) % 360 - 180) <= h["ptol"] and sun <= h["sunmax"])]; break
        p = q
    out.append(r)
json.dump(out, open(R / "hero_nights.json", "w"), separators=(",", ":")); print(len(out), [(str(d0 + dt.timedelta(i)), x) for i, x in enumerate(out) if x and x[4]], out[65])
