"""Sky engine: finds every moment when a body stood at a given azimuth/altitude/phase.

Positions come from astronomy-engine, sampled on a coarse grid and interpolated with cubic
splines, then converted to topocentric apparent alt/az with numpy. Dates in and out are
Gregorian (proleptic before 1582). Times are local mean time (LMT = UT + longitude/15h).
"""
from __future__ import annotations
import datetime as dt
from dataclasses import dataclass, field, asdict
import numpy as np
import astronomy as A
from scipy.interpolate import CubicSpline

KM_AU = A.KM_PER_AU
RE = 6378.1366 / KM_AU
BODIES = {b.name.lower(): b for b in (A.Body.Sun, A.Body.Moon, A.Body.Mercury, A.Body.Venus,
                                      A.Body.Mars, A.Body.Jupiter, A.Body.Saturn)}
GRID_H = {"moon": 1.0, "sun": 12.0}          # hours between exact samples

def ut(d: dt.date | dt.datetime | str) -> float:
    """Days since J2000 (UT) for a Gregorian date."""
    if isinstance(d, str):
        d = dt.datetime.fromisoformat(d)
    if not isinstance(d, dt.datetime):
        d = dt.datetime(d.year, d.month, d.day)
    return (d - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400

def from_ut(u: float) -> dt.datetime:
    return dt.datetime(2000, 1, 1, 12) + dt.timedelta(days=float(u))

def to_julian_calendar(d: dt.date) -> str:
    """Gregorian -> Julian calendar date, as ISO text."""
    jdn = d.toordinal() + 1721425
    c = jdn + 32082; dd = (4 * c + 3) // 1461; e = c - 1461 * dd // 4; m = (5 * e + 2) // 153
    return f"{dd - 4800 + m // 10:04d}-{m + 3 - 12 * (m // 10):02d}-{e - (153 * m + 2) // 5 + 1:02d}"

def from_julian_calendar(y: int, m: int, d: int) -> dt.date:
    a = (14 - m) // 12; yy = y + 4800 - a; mm = m + 12 * a - 3
    jdn = d + (153 * mm + 2) // 5 + 365 * yy + yy // 4 - 32083
    return dt.date.fromordinal(jdn - 1721425)

def refraction(alt):
    a = np.maximum(alt, -1.0)
    r = 1.02 / np.tan(np.radians(a + 10.3 / (a + 5.11))) / 60
    return np.where(alt < -1.0, r * np.clip((alt + 90) / 89, 0, 1), r)

def _geo_eqd(body: str, u0: float, u1: float):
    """Spline of the geocentric equator-of-date vector (AU)."""
    h = GRID_H.get(body, 24.0) / 24
    g = np.arange(u0 - 3 * h, u1 + 4 * h, h)
    out = np.empty((len(g), 3))
    for i, x in enumerate(g):
        t = A.Time(float(x))
        v = A.GeoMoon(t) if body == "moon" else A.GeoVector(BODIES[body], t, True)
        v = A.RotateVector(A.Rotation_EQJ_EQD(t), v)
        out[i] = v.x, v.y, v.z
    return CubicSpline(g, out)

def _gast(u):
    """Apparent sidereal time in radians: exact daily samples, interpolated."""
    g = np.arange(np.floor(u.min()) - 2, np.ceil(u.max()) + 3)
    s = np.array([A.SiderealTime(A.Time(float(x))) for x in g]) * np.pi / 12
    s = np.unwrap(s - (g - g[0]) * 0.0172027912737, period=2 * np.pi)
    return np.interp(u, g, s) + (u - g[0]) * 0.0172027912737 + 2 * np.pi * (u - g[0])

def altaz(vec, gast, lat, lon, elev=0.0):
    """Topocentric apparent altitude/azimuth (deg) of geocentric vectors."""
    la = np.radians(lat); th = gast + np.radians(lon)
    f = 1 / 298.25642; C = 1 / np.sqrt(np.cos(la) ** 2 + (1 - f) ** 2 * np.sin(la) ** 2)
    rc = (C * RE + elev / 1000 / KM_AU) * np.cos(la); rs = ((1 - f) ** 2 * C * RE + elev / 1000 / KM_AU) * np.sin(la)
    x = vec[:, 0] - rc * np.cos(th); y = vec[:, 1] - rc * np.sin(th); z = vec[:, 2] - rs
    ct, st = np.cos(th), np.sin(th)
    south = np.sin(la) * (ct * x + st * y) - np.cos(la) * z
    east = -st * x + ct * y
    up = np.cos(la) * (ct * x + st * y) + np.sin(la) * z
    alt = np.degrees(np.arctan2(up, np.hypot(south, east)))
    az = np.degrees(np.arctan2(east, -south)) % 360
    return alt + refraction(alt), az

def _sep(a, b):
    return np.abs((a - b + 180) % 360 - 180)

@dataclass
class Constraint:
    lat: float; lon: float; start: str; end: str; body: str = "moon"
    az: float | None = None; az_tol: float = 5.0
    alt: tuple[float, float] = (0.0, 90.0)
    phase: float | None = None          # degrees: 0 new, 90 first quarter, 180 full, 270 last quarter
    phase_tol: float = 20.0
    sun_alt: tuple[float, float] = (-18.0, 0.0)
    hours: tuple[float, float] | None = None   # local mean time window, may wrap midnight
    elev: float = 0.0; step_min: float = 2.0

@dataclass
class Night:
    date: str; date_julian: str; lmt_start: str; lmt_mid: str; lmt_end: str
    az: float; alt: float; sun_alt: float; phase: float; illum: float; minutes: float
    ut_mid: str = ""
    fit: float = 0.0      # 0 = dead centre of the measured margins, 1 = only touches the edge

class Ephemeris:
    """Caches splines so that many searches over one period are cheap."""
    def __init__(self, start: str, end: str, bodies=("sun", "moon")):
        self.u0, self.u1 = ut(start), ut(end) + 1
        self.sp = {b: _geo_eqd(b, self.u0, self.u1) for b in set(bodies) | {"sun", "moon"}}

def track(c: Constraint, eph: Ephemeris | None = None, chunk=400_000):
    """Yield arrays (u, az, alt, sun_alt, phase) sampled every step over the period."""
    eph = eph or Ephemeris(c.start, c.end, (c.body,))
    st = c.step_min / 1440
    # local mean midnight to local mean midnight
    u0, u1 = ut(c.start) - c.lon / 360, ut(c.end) + 1 - c.lon / 360
    n = int(round((u1 - u0) / st))
    for k in range(0, n, chunk):
        u = u0 + st * np.arange(k, min(n, k + chunk))
        g = _gast(u); sv = eph.sp["sun"](u); salt, _ = altaz(sv, g, c.lat, c.lon, c.elev)
        m = (salt >= c.sun_alt[0]) & (salt <= c.sun_alt[1])
        if not m.any(): continue
        u, g, sv, salt = u[m], g[m], sv[m], salt[m]
        alt, az = altaz(eph.sp[c.body](u), g, c.lat, c.lon, c.elev)
        mv = eph.sp["moon"](u); eps = np.radians(23.4393 - 3.563e-7 * u)
        lon_ = lambda v: np.arctan2(v[:, 1] * np.cos(eps) + v[:, 2] * np.sin(eps), v[:, 0])
        ph = np.degrees(lon_(mv) - lon_(sv)) % 360
        yield u, az, alt, salt, ph

def mask(c: Constraint, u, az, alt, salt, ph, use_az=True):
    m = (alt >= c.alt[0]) & (alt <= c.alt[1])
    if use_az and c.az is not None: m &= _sep(az, c.az) <= c.az_tol
    if c.phase is not None: m &= _sep(ph, c.phase) <= c.phase_tol
    if c.hours:
        h = ((u + 0.5 + c.lon / 360) % 1) * 24; a, b = c.hours
        m &= ((h >= a) & (h <= b)) if a <= b else ((h >= a) | (h <= b))
    return m

def edge(c: Constraint, az, alt, ph):
    """Largest azimuth/altitude deviation from the centre of the margins, as a fraction of the margin."""
    mid, half = (c.alt[0] + c.alt[1]) / 2, max((c.alt[1] - c.alt[0]) / 2, 1e-6)
    e = np.abs(alt - mid) / half
    if c.az is not None: e = np.maximum(e, _sep(az, c.az) / max(c.az_tol, 1e-6))
    return e

def search(c: Constraint, eph: Ephemeris | None = None) -> list[Night]:
    """Every compatible window. A window is a run of consecutive matching samples."""
    out = []
    for u, az, alt, salt, ph in track(c, eph):
        m = mask(c, u, az, alt, salt, ph)
        i = np.nonzero(m)[0]
        if not len(i): continue
        cut = np.nonzero(np.diff(u[i]) > 1.5 * c.step_min / 1440)[0] + 1
        for run in np.split(i, cut):
            ed = edge(c, az[run], alt[run], ph[run]); a, b, k = run[0], run[-1], run[len(run) // 2]
            loc = lambda x: from_ut(u[x] + c.lon / 360)
            d = loc(k)
            out.append(Night(d.date().isoformat(), to_julian_calendar(d.date()), loc(a).strftime("%H:%M"),
                d.strftime("%H:%M"), loc(b).strftime("%H:%M"), round(float(az[k]), 1), round(float(alt[k]), 2),
                round(float(salt[k]), 1), round(float(ph[k]), 1), round(float((1 - np.cos(np.radians(ph[k]))) / 2), 2),
                round(float(u[b] - u[a]) * 1440 + c.step_min), from_ut(u[k]).strftime("%Y-%m-%dT%H:%MZ"), round(float(ed.min()), 2)))
    return out

def by_chance(c: Constraint, eph: Ephemeris | None = None) -> dict:
    """How many nights would match if the painter had looked in a random direction?

    Keeps altitude, phase, twilight and period as measured, and slides the azimuth across every
    direction in which the body can be seen at that altitude. Returns the mean number of
    compatible nights and the share of directions with at least one.
    """
    nights: dict[int, list[float]] = {}
    for u, az, alt, salt, ph in track(c, eph):
        m = mask(c, u, az, alt, salt, ph, use_az=False)
        for x, a in zip(np.floor(u[m] + c.lon / 360).astype(int), az[m]):   # noon-to-noon local nights
            nights.setdefault(int(x), []).append(a)
    if not nights or c.az is None:
        return {"nights_any_azimuth": len(nights), "expected_by_chance": None, "p_at_least_one": None}
    cov = np.zeros(360, int)
    for v in nights.values():
        hit = np.zeros(360, bool)
        for a in np.unique(np.round(v)):
            k = np.arange(np.ceil(a - c.az_tol), np.floor(a + c.az_tol) + 1).astype(int) % 360; hit[k] = True
        cov += hit
    seen = cov > 0; reach = np.zeros(360, bool)
    allaz = np.unique(np.round(np.concatenate([np.asarray(v) for v in nights.values()])).astype(int) % 360)
    reach[allaz] = True
    lo_hi = reach | seen
    return {"nights_any_azimuth": len(nights), "expected_by_chance": round(float(cov[lo_hi].mean()), 2),
            "p_at_least_one": round(float(seen[lo_hi].mean()), 3)}

def position(body: str, when_ut: str, lat: float, lon: float, elev=0.0) -> dict:
    """Exact apparent position straight from astronomy-engine (no interpolation)."""
    t = A.Time(ut(when_ut.rstrip("Z"))); o = A.Observer(lat, lon, elev)
    e = A.Equator(BODIES[body], t, o, True, True); h = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal)
    r = {"az": round(h.azimuth, 2), "alt": round(h.altitude, 2)}
    if body == "moon": r["phase"] = round(A.MoonPhase(t), 1)
    return r
