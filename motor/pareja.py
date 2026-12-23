"""Moon next to a bright planet: nights when a planet stood at a given angle and distance from a full Moon."""
import math, astronomy as A
from .cielo import ut
PL = {"Venus": A.Body.Venus, "Mars": A.Body.Mars, "Jupiter": A.Body.Jupiter, "Saturn": A.Body.Saturn}
def pairs(lat, lon, start, end, sep=(1, 10), angle=(65, 25), phase=(180, 28), alt=(0.5, 12), sun=(-90, 0), maxmag=0.8, step=10, want_alt=None):
    # The moment kept for each evening is the one that best fits the painted angle and, if given, the painted height

    o = A.Observer(lat, lon, 0); out = {}; t = ut(start + "T00:00:00"); e = ut(end + "T00:00:00")
    while t < e:
        T = A.Time(t); p = A.MoonPhase(T)
        if abs((p - phase[0] + 180) % 360 - 180) > phase[1]: t += .25 if abs((p - phase[0] + 180) % 360 - 180) > phase[1] + 4 else step / 1440; continue
        def h(b): q = A.Equator(b, T, o, True, True); z = A.Horizon(T, o, q.ra, q.dec, A.Refraction.Normal); return z.azimuth, z.altitude
        maz, mal = h(A.Body.Moon)
        if alt[0] <= mal <= alt[1] and sun[0] <= h(A.Body.Sun)[1] <= sun[1]:
            for n, b in PL.items():
                mag = A.Illumination(b, T).mag
                if mag > maxmag: continue
                paz, pal = h(b); dx = ((paz - maz + 180) % 360 - 180) * math.cos(math.radians((mal + pal) / 2)); dy = pal - mal; d = math.hypot(dx, dy); an = math.degrees(math.atan2(dy, dx))
                if sep[0] <= d <= sep[1] and abs((an - angle[0] + 180) % 360 - 180) <= angle[1]:
                    l = t + lon / 360; k = (int(math.floor(l + .5)), n); r = (abs((an - angle[0] + 180) % 360 - 180) + (4 * abs(mal - want_alt) if want_alt is not None else 0), tuple(int(v) for v in A.Time(l).Calendar()[:5]), round(maz), round(mal, 1), round(d, 1), round(an), round(mag, 1), round(p))
                    if k not in out or r[0] < out[k][0]: out[k] = r
        t += step / 1440
    return [(n, *r[1:]) for (_, n), r in sorted(out.items())]
if __name__ == "__main__":
    for r in pairs(51.4915, -0.1265, "1793-05-01", "1797-04-15"): print(*r, sep=" | ")
