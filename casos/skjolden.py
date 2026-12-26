"""J. C. Dahl, 'Skjolden i måneskinn', 1850 (Nasjonalmuseet NG.K&H.B.02847): where he stood and where the Moon was. Skyline read from the museum's image, 2000 px wide. No date is used here."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from motor import encaje
P = [(0,335),(100,375),(230,405),(280,450),(390,470),(490,490),(545,560),(575,625),(578,690),(610,660),(680,615),(740,620),(800,655),(870,665),(930,625),(985,570),(1080,540),(1160,490),(1220,490),(1300,470),(1330,425),(1400,408),(1480,405),(1530,375),(1650,320),(1740,300),(1820,250),(1900,225),(1965,190),(1999,205)]
MOON = (750, 435)
if __name__ == "__main__":
    obs = [(round(61.482 + .003 * i, 4), round(7.580 + .006 * j, 4), 12) for i in range(7) for j in range(9)]
    F = encaje.fit(P, obs, (170, 300), (18, 60), km=40)
    for r in F[:8]: print({k: round(v, 4) if isinstance(v, float) else v for k, v in r.items()}, "Moon az", round(encaje.azimuth(r, MOON[0]), 1), "alt from the fitted level", round((r["y_level"] - MOON[1]) / r["px_deg"], 1), "/ stretch", round((r["y_level"] - MOON[1]) / r["px_deg"] / r["stretch"], 1))

def nights(start, end):
    """Every 5 minutes: Moon at azimuth 219 +- 6, height 18 +- 7, at least 60 % lit, Sun below -0.8. Margins written in the diary before this was run."""
    import astronomy as A, datetime as dt
    ob = A.Observer(61.496, 7.606, 12); out = {}; t = dt.datetime.fromisoformat(start); e = dt.datetime.fromisoformat(end)
    while t < e:
        T = A.Time.Make(t.year, t.month, t.day, t.hour, t.minute, 0); m = A.Equator(A.Body.Moon, T, ob, True, True); h = A.Horizon(T, ob, m.ra, m.dec, A.Refraction.Normal)
        if 213 <= h.azimuth <= 225:
            s = A.Equator(A.Body.Sun, T, ob, True, True); hs = A.Horizon(T, ob, s.ra, s.dec, A.Refraction.Normal); il = A.Illumination(A.Body.Moon, T).phase_fraction; ph = A.MoonPhase(T); lmt = t + dt.timedelta(hours=7.606 / 15)
            k = (lmt - dt.timedelta(hours=12)).date(); q = abs(h.azimuth - 219); ok = 11 <= h.altitude <= 25 and il >= .6 and hs.altitude < -.8
            if k not in out or q < out[k][0]: out[k] = (q, lmt.strftime("%H:%M"), round(h.azimuth), round(h.altitude, 1), round(il * 100), "waxing" if ph < 180 else "waning", round(hs.altitude, 1), ok)
        t += dt.timedelta(minutes=5)
    return out
