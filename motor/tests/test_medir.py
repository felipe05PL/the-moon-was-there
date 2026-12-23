import sys, pathlib, time; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
import numpy as np
from motor.medir import *; from motor.estrellas import solve, catalogue, false_alarm
def test_measure_recovers_known_view():
    # synthetic view from Venice, Riva degli Schiavoni, looking 235 deg, 45 deg wide
    o = (45.4340, 12.3445, 5); w, h, f = 1000, 700, 1000 / 2 / np.tan(np.radians(22.5)); L = []
    for la, lo, ht in ((45.4294, 12.3432, 60), (45.4307, 12.3346, 45), (45.4256, 12.3327, 40)):
        b = (bearing(o[0], o[1], la, lo) - 215 + 180) % 360 - 180; e = elevation_angle(distance(o[0], o[1], la, lo), ht, 5)
        L.append(dict(x=w / 2 + f * np.tan(np.radians(b)), y=480 - np.tan(np.radians(e)) * f / np.cos(np.radians(b)), lat=la, lon=lo, height=ht))
    r = measure(o, L, (w / 2 + f * np.tan(np.radians(10)), 480 - np.tan(np.radians(12)) * f / np.cos(np.radians(10))), (w, h), horizon_y=480 + 0.0655 * np.pi / 180 * f, boot=60)
    assert abs(r["az"] - 225) < .3 and abs(r["alt"] - 12) < .3, r
def test_star_solver_on_synthetic_orion():
    S, V, N = catalogue(); k = [i for i in range(len(N)) if "Ori" in N[i] and V[i] < 3.4]; k.sort(key=lambda i: V[i]); c = S[k].mean(0); c /= np.linalg.norm(c)
    x = np.cross([0, 0, 1], c); x /= np.linalg.norm(x); y = np.cross(x, c); f = 1000 / 2 / np.tan(np.radians(20)); w = S[k]; z = w @ c
    D = np.c_[500 - f * (w @ x) / z, 500 + f * (w @ y) / z] + np.random.default_rng(0).normal(0, 4, (len(k), 2))
    r = solve(D, (1000, 1000), fov=(30, 50), steps=12, top=1)[0]; assert r["matched"] >= len(k) - 1 and sum("Ori" in (s or "") for s in r["stars"]) >= len(k) - 1, r
if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): t = time.time(); f(); print("ok", k, round(time.time() - t, 1), "s")

def test_bunched_landmarks_are_refused():
    """Three landmarks within 7 degrees on one side cannot fix the scale: must raise, not return field of view 0 (found in the Homer case)."""
    from motor.medir import measure
    L = [dict(x=900, lat=43.45, lon=-70.33), dict(x=950, lat=43.40, lon=-70.332), dict(x=990, lat=43.45, lon=-70.338)]
    try: m = measure((43.53, -70.32, 6), L, (300, 100), (1000, 800), horizon_y=500)
    except ValueError: return
    assert m["field_of_view_deg"] > 5 and m["alt"] > 0
