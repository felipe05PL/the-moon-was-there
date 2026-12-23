import random, sys, pathlib, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from motor.cielo import *

BASE = dict(lat=43.783, lon=4.834, start="1889-05-08", end="1890-05-16", body="moon", az=126,
            alt=(4.0, 5.25), phase=180, phase_tol=20, sun_alt=(-18, 0), step_min=1)

def test_moonrise():
    r = search(Constraint(az_tol=1, **BASE)); best = min(r, key=lambda n: n.fit)
    assert best.date == "1889-07-13" and best.lmt_start <= "21:07" <= best.lmt_end, r
    # 13 June only grazes the corner of the margins, for one minute: reported, never hidden
    rest = [n for n in r if n is not best]
    assert [n.date for n in rest] == ["1889-06-13"] and rest[0].minutes <= 2 and rest[0].fit > .95, r
    assert [n.date for n in search(Constraint(az_tol=.75, **BASE))] == ["1889-07-13"]

def test_may16_is_excluded_by_sun_and_phase():
    b = {**BASE, "start": "1889-05-16", "end": "1889-05-16"}
    assert not search(Constraint(az_tol=1, **b))
    r = search(Constraint(az_tol=1, **{**b, "phase_tol": 30, "sun_alt": (-20, 0)}))
    assert len(r) == 1 and r[0].sun_alt < -18 and r[0].phase - 180 > 20, r

def test_against_exact_positions():
    random.seed(1)
    for body in ("moon", "sun", "venus", "jupiter"):
        for _ in range(60):
            y = random.randint(1500, 1945); d = f"{y}-{random.randint(1,12):02d}-{random.randint(1,28):02d}"
            la, lo = random.uniform(-45, 62), random.uniform(-120, 140)
            c = Constraint(la, lo, d, d, body, alt=(3, 80), sun_alt=(-90, 90), step_min=60)
            for u, az, alt, s, ph in track(c):
                for k in range(0, len(u), 7):
                    if not 3 < alt[k] < 85: continue
                    p = position(body, from_ut(u[k]).isoformat(), la, lo)
                    assert abs(p["alt"] - alt[k]) < .03, (body, d, p, alt[k])
                    assert _s(p["az"], az[k]) * np.cos(np.radians(p["alt"])) < .03, (body, d, p, az[k])

def _s(a, b): return abs((a - b + 180) % 360 - 180)

def test_calendars():
    assert to_julian_calendar(dt.date(1582, 10, 15)) == "1582-10-05"
    assert from_julian_calendar(1582, 10, 5) == dt.date(1582, 10, 15)
    assert to_julian_calendar(from_julian_calendar(1500, 2, 29)) == "1500-02-29"

if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): t = time.time(); f(); print("ok", k, round(time.time() - t, 1), "s")
    for tol in (1, 2, 3, 5):
        c = Constraint(az_tol=tol, **BASE); r = search(c)
        print(f"az ±{tol}: {len(r)}", [(n.date, n.lmt_mid, n.fit) for n in r], by_chance(c))
    t = time.time(); c = Constraint(**{**BASE, "start": "1800-01-01", "end": "1849-12-31", "step_min": 2}, az_tol=2)
    print("50 años:", len(search(c)), "noches en", round(time.time() - t, 1), "s")
