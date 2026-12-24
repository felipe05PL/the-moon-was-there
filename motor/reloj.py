"""Clock and shadows: which days of the year put the Sun in the measured direction at the time shown by a painted clock?

python -m motor.reloj LAT LON YEAR HH:MM MIN_ERR AZ AZ_ERR [ALT ALT_ERR] [--mean|--solar|--italian]
--solar   clock set by a sundial (usual before about 1800-1840): local apparent time
--mean    clock set to local mean time (usual later, before time zones)
--italian hours counted from sunset (half an hour after it, the evening bell), as in Venice until 1797
AZ is the direction of the Sun (opposite to the shadows), degrees from true north. Margins must be fixed before running this."""
import sys, math, astronomy as A
def sun(t, o): e = A.Equator(A.Body.Sun, t, o, True, True); h = A.Horizon(t, o, e.ra, e.dec, A.Refraction.Normal); return h.azimuth, h.altitude, e.ra
def apparent(t, o):
    """local apparent solar time, hours"""
    e = A.Equator(A.Body.Sun, t, o, True, True); return (A.HourAngle(A.Body.Sun, t, o) + 12) % 24
def days(lat, lon, year, clock, err_min, az, az_err, alt=None, alt_err=None, mode="solar", step=4):
    o = A.Observer(lat, lon, 0); out = []; t0 = A.Time.Make(year, 1, 1, 0, 0, 0); n = 366 if year % 4 == 0 and (year % 100 or year % 400 == 0) else 365
    for d in range(n):
        mid = t0.AddDays(d - lon / 360); best = None
        bell = None
        if mode == "italian":
            s = A.SearchRiseSet(A.Body.Sun, o, A.Direction.Set, mid.AddDays(-.3), 1); bell = s.AddDays(.5 / 24)  # hour 0 = half an hour after the previous sunset
        for k in range(0, 1440, step):
            t = mid.AddDays(k / 1440)
            if mode == "mean": c = k / 60
            elif mode == "italian": c = ((t.ut - bell.ut) * 24) % 24
            else: c = apparent(t, o)
            dial = 24 if mode == "italian" else 12; dt = abs((c - clock + dial / 2) % dial - dial / 2) * 60   # a dial does not tell morning from evening
            if dt > err_min: continue
            a, h, _ = sun(t, o)
            if h < 2: continue
            da = abs((a - az + 180) % 360 - 180)
            if da > az_err or (alt is not None and abs(h - alt) > alt_err): continue
            f = max(da / az_err, dt / err_min, abs(h - alt) / alt_err if alt is not None else 0)
            if best is None or f < best[0]: best = (f, a, h)
        if best: out.append((d + 1, *best))
    return out
def runs(L):
    r = []
    for x in L:
        if r and x[0] - r[-1][1] <= 2: r[-1][1] = x[0]
        else: r.append([x[0], x[0]])
    return r
def name(year, d): t = A.Time.Make(year, 1, 1, 12, 0, 0).AddDays(d - 1); return str(t)[:10]
if __name__ == "__main__":
    m = next((a[2:] for a in sys.argv if a.startswith("--")), "solar"); v = [a for a in sys.argv[1:] if not a.startswith("--")]; hh, mm = v[3].split(":")
    L = days(float(v[0]), float(v[1]), int(v[2]), int(hh) + int(mm) / 60, float(v[4]), float(v[5]), float(v[6]), *([float(v[7]), float(v[8])] if len(v) > 8 else []), mode=m)
    print(m, len(L), "days:", ", ".join(f"{name(int(v[2]), a)}..{name(int(v[2]), b)[5:]}" for a, b in runs(L)) or "none: clock and Sun disagree")
