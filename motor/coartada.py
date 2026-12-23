"""Alibi check: what did the Moon really look like on a known night, and does the painting agree?"""
from __future__ import annotations
import numpy as np
from .cielo import Constraint, Ephemeris, track, from_ut, ut, _sep, BODIES
import astronomy as A

def limb_angle(when, lat, lon):
    """Direction of the lit side as seen by an upright observer: 0 = up, 90 = right, 180 = down, 270 = left."""
    t = A.Time(when); o = A.Observer(lat, lon, 0); v = []
    for b in (A.Body.Moon, A.Body.Sun):
        e = A.Equator(b, t, o, True, True); h = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Airless); v.append(np.radians([h.altitude, h.azimuth]))
    (a1, z1), (a2, z2) = v; dz = z2 - z1
    return float(np.degrees(np.arctan2(np.sin(dz) * np.cos(a2), np.cos(a1) * np.sin(a2) - np.sin(a1) * np.cos(a2) * np.cos(dz))) % 360)

PHASES = [(0, 6, "new"), (6, 70, "waxing crescent"), (70, 110, "first quarter"), (110, 165, "waxing gibbous"), (165, 195, "full"),
          (195, 250, "waning gibbous"), (250, 290, "last quarter"), (290, 354, "waning crescent"), (354, 361, "new")]
def phase_name(p): return next(n for a, b, n in PHASES if a <= p % 360 < b)

def night(date, lat, lon, hours=(17, 31), body="moon", step=10):
    """Track of the body from `hours[0]` to `hours[1]` local mean time (24+ = after midnight)."""
    import datetime as dt
    d = dt.date.fromisoformat(date); c = Constraint(lat, lon, date, (d + dt.timedelta(days=1)).isoformat(), body, alt=(-90, 90), sun_alt=(-90, 90), step_min=step)
    rows = []
    for u, az, alt, salt, ph in track(c):
        h = (u - (ut(date) - lon / 360)) * 24
        for i in np.nonzero((h >= hours[0]) & (h <= hours[1]))[0]:
            rows.append({"lmt": "%02d:%02d" % divmod(round(float(h[i]) * 60) % 1440, 60), "h": round(float(h[i]), 2), "az": round(float(az[i]), 1), "alt": round(float(alt[i]), 1), "sun_alt": round(float(salt[i]), 1), "phase": round(float(ph[i]), 1), "u": float(u[i])})
    return rows

def rise_set(u, lat, lon):
    """Moonrise before and moonset after the moment u (days UT, Moon up), in local mean time."""
    import astronomy as A
    o, t = A.Observer(lat, lon, 0), A.Time(u); f = lambda x: "%02d:%02d" % divmod(round(((x.ut + .5 + lon / 360) % 1) * 1440) % 1440, 60)
    r, q = A.SearchRiseSet(A.Body.Moon, o, A.Direction.Rise, t, -1.2), A.SearchRiseSet(A.Body.Moon, o, A.Direction.Set, t, 1.2)
    return (f(r) if r else None, f(q) if q else None)

def alibi(date, lat, lon, hours=(17, 31), painted=None):
    """painted = {"phase": full|gibbous|half|crescent, "lit": left|right|top|bottom, "alt": (lo,hi), "az": (centre,tol)}"""
    R = night(date, lat, lon, hours); up = [r for r in R if r["alt"] > 0 and r["sun_alt"] < 3]; p = R[len(R) // 2]["phase"]
    out = {"date": date, "phase_deg": p, "phase_name": phase_name(p), "illuminated": round(float((1 - np.cos(np.radians(p))) / 2), 2),
           "moon_up": bool(up), "visible_from": up[0]["lmt"] if up else None, "visible_to": up[-1]["lmt"] if up else None, "max_alt": max((r["alt"] for r in up), default=None)}
    if up:
        m = up[len(up) // 2]; out["lit_angle"] = round(limb_angle(m["u"], lat, lon)); out["lit_side"] = ("top", "right", "bottom", "left")[int(((out["lit_angle"] + 45) % 360) // 90)]
    if painted:
        ok = {}; f = out["illuminated"]
        rng = {"full": (.90, 1), "gibbous": (.55, .985), "half": (.32, .68), "crescent": (.01, .42)}.get(painted.get("phase"))
        if rng: ok["phase"] = bool(rng[0] <= f <= rng[1])
        if painted.get("lit") in ("left", "right") and out.get("lit_angle") is not None and f < .97: s = np.sin(np.radians(out["lit_angle"])); ok["lit_side"] = bool((s > -.2) if painted["lit"] == "right" else (s < .2))
        ok["above_horizon"] = bool(up)
        if painted.get("alt"): U = [r for r in up if painted["alt"][0] <= r["alt"] <= painted["alt"][1]]; ok["altitude"] = bool(U)
        else: U = up
        if painted.get("az"): U = [r for r in U if _sep(r["az"], painted["az"][0]) <= painted["az"][1]]; ok["direction"] = bool(U)
        if U: out["matching_window"] = [U[0]["lmt"], U[-1]["lmt"]]
        out["checks"] = ok; out["verdict"] = "agrees" if all(ok.values()) else "contradicts"
    return out

def chance_of_passing(lat, lon, painted, hours=(17, 31), date=None, n=59):
    """Share of nights in the two lunations around the date that would pass the same test."""
    import datetime as dt
    d = dt.date.fromisoformat(date); r = [alibi((d + dt.timedelta(days=k)).isoformat(), lat, lon, hours, painted)["verdict"] == "agrees" for k in range(-n // 2, n // 2)]
    return round(sum(r) / len(r), 2)
