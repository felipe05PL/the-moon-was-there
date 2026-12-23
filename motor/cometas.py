"""Where a comet stood above the horizon, and how its tail leaned, from a saved JPL Horizons table (motor/horizons.py).
python -m motor.cometas <table> <lat> <lon>"""
import sys, math, datetime as dt, astronomy as A
from .horizons import rows
def star(ra, de, t, o):
    A.DefineStar(A.Body.Star1, ra % 24, de, 1000); e = A.Equator(A.Body.Star1, t, o, True, True); q = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal); return q.azimuth, q.altitude
def body(b, t, o):
    e = A.Equator(b, t, o, True, True); q = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal); return q.azimuth, q.altitude
def track(table, lat, lon):
    o = A.Observer(lat, lon, 0); out = []
    for r in rows(table):
        d = dt.datetime.strptime(r[0], "%Y-%b-%d %H:%M"); t = A.Time.Make(d.year, d.month, d.day, d.hour, d.minute, 0); ra = sum(float(x) / 60 ** i for i, x in enumerate(r[3].split())); s = r[4].split(); de = (-1 if s[0][0] == "-" else 1) * sum(abs(float(x)) / 60 ** i for i, x in enumerate(s)); pa = math.radians(float(r[11])); k = math.radians(1); d0 = math.radians(de)
        d1 = math.asin(math.sin(d0) * math.cos(k) + math.cos(d0) * math.sin(k) * math.cos(pa)); r1 = ra + math.degrees(math.atan2(math.sin(pa) * math.sin(k) * math.cos(d0), math.cos(k) - math.sin(d0) * math.sin(d1))) / 15
        a, b = star(ra, de, t, o), star(r1, math.degrees(d1), t, o); dx = ((b[0] - a[0] + 180) % 360 - 180) * math.cos(math.radians(a[1])); su, mo = body(A.Body.Sun, t, o), body(A.Body.Moon, t, o)
        out.append(dict(ut=d, lmt=(d.hour + d.minute / 60 + lon / 15) % 24, az=a[0], alt=a[1], lean=math.degrees(math.atan2(dx, b[1] - a[1])), sun=su, moon=mo, moon_lit=A.Illumination(A.Body.Moon, t).phase_fraction, ra=ra, dec=de, elong=float(r[9])))
    return out
if __name__ == "__main__":
    for x in track(sys.argv[1], float(sys.argv[2]), float(sys.argv[3])): print(f"{x['ut']:%Y-%m-%d %H:%M} UT {int(x['lmt']):02d}:{int(x['lmt']%1*60):02d} LMT comet az {x['az']:.0f} alt {x['alt']:.1f} tail leans {x['lean']:+.0f}° (+right) | Sun az {x['sun'][0]:.0f} alt {x['sun'][1]:.1f} | Moon az {x['moon'][0]:.0f} alt {x['moon'][1]:.0f} {x['moon_lit']:.0%} | from Sun {x['elong']:.0f}°")
