"""Every total or annular eclipse of the Sun seen from one place, with the planets around it.
python -m motor.eclipses lat lon year0 year1 [min obscuration, default .97]"""
import sys, math, astronomy as A
PL = [("Mercury", A.Body.Mercury), ("Venus", A.Body.Venus), ("Mars", A.Body.Mars), ("Jupiter", A.Body.Jupiter), ("Saturn", A.Body.Saturn)]
def hor(b, t, o):
    e = A.Equator(b, t, o, True, True); q = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal); return q.azimuth, q.altitude
def eclipses(lat, lon, y0, y1, least=.97):
    o = A.Observer(lat, lon, 0); t = A.Time.Make(y0, 1, 1, 0, 0, 0); out = []
    while True:
        e = A.SearchLocalSolarEclipse(t, o); p = e.peak.time; u = p.Utc()
        if u.year > y1: return out
        if e.obscuration >= least and e.peak.altitude > -.5:
            s = hor(A.Body.Sun, p, o); f = lambda x: round((x.time.ut % 1 * 24 + 12 + lon / 15) % 24, 2) if x else None
            out.append(dict(date=u.date().isoformat(), kind=e.kind.name, obscuration=round(e.obscuration, 4), lmt=f(e.peak), begins=f(e.partial_begin), ends=f(e.partial_end), minutes=round((e.total_end.time.ut - e.total_begin.time.ut) * 1440, 1) if e.total_begin else None, az=round(s[0], 1), alt=round(s[1], 1), planets={n: dict(az=round(q[0], 1), alt=round(q[1], 1), left=round((q[0] - s[0] + 180) % 360 - 180, 1), up=round(q[1] - s[1], 1), mag=round(A.Illumination(b, p).mag, 1)) for n, b in PL if (q := hor(b, p, o))[1] > 0}))
        t = p.AddDays(10)
if __name__ == "__main__":
    a = [float(x) for x in sys.argv[1:]]
    for e in eclipses(a[0], a[1], int(a[2]), int(a[3]), *(a[4:5])): print({k: v for k, v in e.items() if k != "planets"}, "\n   ", {k: (v["left"], v["up"], v["mag"]) for k, v in e["planets"].items()})
