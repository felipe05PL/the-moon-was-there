"""Shape of a partially eclipsed Sun, to compare with a painted one: python -m motor.eclipse_forma lat lon yyyy mm dd hourUT [elev]"""
import math, sys, astronomy as A
def shape(lat, lon, t, elev=200):
    o = A.Observer(lat, lon, elev); r = []
    for b in (A.Body.Sun, A.Body.Moon):
        e = A.Equator(b, t, o, True, True); q = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal); r.append((q.azimuth, q.altitude, e.dist * A.KM_PER_AU))
    s, m = r; rs, rm = math.degrees(math.asin(695700 / s[2])), math.degrees(math.asin(1737.4 / m[2])); x, y = (s[0] - m[0]) * math.cos(math.radians(s[1])), s[1] - m[1]; d = math.hypot(x, y)
    return dict(crescent=min(1, (rs - rm + d) / (2 * rs)), size=rm / rs, lit=math.degrees(math.atan2(y, x)), az=s[0], alt=s[1])
if __name__ == "__main__":
    lat, lon, y, m, d, h = [float(v) for v in sys.argv[1:7]]
    for k in range(-60, 65, 10):
        t = A.Time.Make(int(y), int(m), int(d), 0, 0, 0).AddDays(h / 24 + k / 1440); q = shape(lat, lon, t); print(f"{(h + k / 60 + lon / 15) % 24:5.2f}h LMT crescent {q['crescent']:.3f} size {q['size']:.3f} lit {q['lit']:.0f} az {q['az']:.0f} alt {q['alt']:.0f}")
