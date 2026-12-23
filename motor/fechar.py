"""Case file -> dates. Reads casos/fichas/<id>.json, writes casos/resultados/<id>.json.

Confidence rules (written down before running any new case):
  secure    exactly one night (or one night clearly best-centred among neighbours of the same lunation) AND at least one
            independent dated clue supports it AND the site is `sure`
            [tightened 23 Dec 2026 09:59 after the Nuenen case: the best night must also sit in the inner half of the margins (fit <= 0.5)]
  probable  at most 6 candidate nights in at most 3 lunations, or one night without independent support
  shortlist 7 to 40 nights, given as a list; also any case whose best night only touches the edge of the margins (fit > 0.8)
  approximate (added 23 Dec 2026 18:30, see margenes.json) runs of days instead of a list: the Sun over a known skyline, or 21 to 60 Moon nights in one season
  undatable more than 20 nights, or no usable direction
  no_match  nothing fits: the sky was invented, moved, or an assumption is wrong
"""
from __future__ import annotations
import math, json, sys, pathlib, datetime as dt, textwrap
from .cielo import Constraint, Ephemeris, search, by_chance
from .medir import measure, bearing
ROOT = pathlib.Path(__file__).resolve().parents[1]; M = json.load(open(ROOT / "motor/margenes.json"))

def spot(s, v, fitted=None):
    """How far the direction and the height move when the painter stands a little to the side (rule `spot` in margenes.json)."""
    o = s["observer"]; d = M["spot"]["metres"][s["certainty"]]; L = [l for l in v.get("landmarks") or [] if l.get("lat")]; A, H = [], []
    if not L or v.get("spot_checked"): return 0.0, 0.0
    for k in range(8):
        a = math.radians(45 * k); la, lo = o["lat"] + d * math.cos(a) / 111195, o["lon"] + d * math.sin(a) / 111195 / math.cos(math.radians(o["lat"]))
        if fitted:
            try: m = measure((la, lo, o.get("eye_m", 2)), v["landmarks"], (v["target"]["x"], v["target"]["y"]), v["size"], v.get("horizon_y"), floor=1.0, boot=0)
            except ValueError: continue
            if m["fit_rms_deg"] > max(1.5, 1.5 * fitted["fit_rms_deg"]): continue   # from there the towers would not line up as painted
            A.append(abs((m["az"] - fitted["az"] + 180) % 360 - 180)); H.append(abs(m["alt"] - fitted["alt"]))
        else: A.append(sorted(abs((bearing(la, lo, l["lat"], l["lon"]) - bearing(o["lat"], o["lon"], l["lat"], l["lon"]) + 180) % 360 - 180) for l in L)[len(L) // 2])
    return max(A, default=0.0), max(H, default=0.0)
def constraint(c):
    s, v = c["site"], c.get("view", {}); o = s["observer"]; note = []
    if len(v.get("landmarks") or []) >= 2 and v.get("target"):
        m = measure((o["lat"], o["lon"], o.get("eye_m", 2)), v["landmarks"], (v["target"]["x"], v["target"]["y"]), v["size"], v.get("horizon_y"), floor=1.0)
        az, alt, ae, le = m["az"], m["alt"], m["az_err"], m["alt_err"]; tol = max(ae, M["azimuth_deg"][s["certainty"]]); at = max(le, M["altitude_deg"]["measured"]); da, dh = spot(s, v, m); note.append(m)
        if len(v["landmarks"]) < 3 and v.get("altitude") is not None: at = max(at, abs(alt - v["altitude"]) + v.get("altitude_err", 0) if abs(alt - v["altitude"]) > at else at)
    else:
        az = v.get("azimuth"); tol = max(v.get("azimuth_err", 0), M["azimuth_deg"][s["certainty"]]); alt = v.get("altitude"); at = max(v.get("altitude_err", 0), M["altitude_deg"]["estimated"]); da, dh = spot(s, v)
    if da or dh: tol, at = math.hypot(tol, da), math.hypot(at, dh); note.append({"spot_shift_deg": [round(da, 1), round(dh, 1)]})
    ph = c["sky"].get("phase"); p, pt = (M["phase_deg"][ph] if ph else (None, 20)); sun = M["sun_altitude_deg"][c["sky"].get("light", "dusk_or_night")]
    if c["sky"].get("body") == "sun": sun, p, ph = (-90, 90), None, None   # the altitude margin already says how high the Sun stood
    q = c["sky"].get("lit_measured")   # lit share measured on the pixels: replaces the wide default for that phase name
    if q and p is not None:
        e = lambda f: math.degrees(math.acos(1 - 2 * min(1, max(0, f)))); lo, hi = e(q["value"] - q["err"]), e(q["value"] + q["err"]); mid, pt = (lo + hi) / 2, (hi - lo) / 2; p = mid if p < 180 else 360 - mid
    a = (max(-0.5, alt - at), alt + at) if alt is not None else tuple(v.get("altitude_range", (0, 80)))
    w = c["window"]; return Constraint(o["lat"], o["lon"], w["start"], w["end"], c["sky"].get("body", "moon"), az, tol, a, p, pt, tuple(sun), tuple(c["sky"]["hours"]) if c["sky"].get("hours") else None), note

def clue_ok(date, clues):
    d = dt.date.fromisoformat(date); yes, no, weak = [], [], []
    for q in clues:
        r = q.get("supports") or {}
        if not r: continue
        ok = all([("months" not in r) or d.month in r["months"], ("after" not in r) or date >= r["after"], ("before" not in r) or date <= r["before"], ("weekday" not in r) or d.weekday() in r["weekday"], ("not_between" not in r) or not (r["not_between"][0] <= date <= r["not_between"][1])])
        (yes if ok else weak if q.get("strength") == "weak" else no).append(textwrap.shorten(q["text"], 160, placeholder="…"))
    return yes, no

def lunations(N): 
    ds = sorted({dt.date.fromisoformat(n.date) for n in N}); g = []
    for d in ds:
        if g and (d - g[-1][-1]).days <= 6: g[-1].append(d)
        else: g.append([d])
    return g

def runs(D, gap=3):
    """Days -> [[first, last, count]] joining days no more than `gap` apart."""
    g = []
    for d in sorted(dt.date.fromisoformat(x) for x in set(D)):
        if g and (d - g[-1][1]).days <= gap: g[-1][1] = d; g[-1][2] += 1
        else: g.append([d, d, 1])
    return [[str(a), str(b), n] for a, b, n in g]

def approximate(k, keep, rs):
    """Level fixed in margenes.json on 23 Dec 2026 18:30, before computing the rescue batch."""
    if not keep or k.az is None: return False
    years = sorted({r[0][:4] for r in rs})
    if len(years) > 3: return False
    if k.body == "sun": return k.az_tol <= 10 and all((dt.date.fromisoformat(b) - dt.date.fromisoformat(a)).days < 45 for a, b, _ in rs) and max(sum(r[0][:4] == y for r in rs) for y in years) <= 2
    return k.body == "moon" and k.az_tol <= 20 and 21 <= len(keep) <= 60 and len({r["date"][5:7] for r in keep}) <= 4

def run_pair(c):
    """Full Moon plus a bright planet: the angle of the pair replaces the compass direction."""
    from .pareja import pairs; import astronomy as A, math
    q = c["pair"]; o = c["site"]["observer"]; w = c["window"]; v = c["view"]; ph = M["phase_deg"][c["sky"]["phase"]]; alt = (0.5, v["altitude"] + max(v["altitude_err"], M["altitude_deg"]["estimated"])); sun = tuple(M["sun_altitude_deg"][c["sky"]["light"]]); err = 2 * q["angle_err"]
    P = pairs(o["lat"], o["lon"], w["start"], w["end"], tuple(q["sep"]), (q["angle"], 180), ph, alt, sun, want_alt=v["altitude"]); inaz = [r for r in P if abs((r[2] - v["azimuth"] + 180) % 360 - 180) <= v["azimuth_err"]]; R = []
    for n, cal, az, al, d, an, mag, p in inaz:
        if abs((an - q["angle"] + 180) % 360 - 180) > err: continue
        y, m, dd, hh, mm = cal; day = f"{y:04d}-{m:02d}-{dd:02d}"; yes, no = clue_ok(day, c.get("clues", [])); t = f"{hh:02d}:{mm:02d}"; u = dt.datetime(y, m, dd, hh, mm) - dt.timedelta(hours=o["lon"] / 15)
        R.append(dict(date=day, lmt_start=t, lmt_mid=t, lmt_end=t, az=az, alt=al, phase=p, illum=(1 - math.cos(math.radians(p))) / 2, ut_mid=u.isoformat(), fit=round(abs(an - q["angle"]) / err, 2), planet=n, separation=d, angle=an, magnitude=mag, clues_for=yes + [f"{n}, magnitude {mag}, {d} degrees away at an angle of {an} degrees"], clues_against=no))
    R.sort(key=lambda r: r["fit"]); keep = [r for r in R if not r["clues_against"]]; n = len(keep); L = lunations([type("n", (), r) for r in keep]); y = (dt.date.fromisoformat(w["end"]) - dt.date.fromisoformat(w["start"])).days / 365.25
    return {"id": c["id"], "computed_at": dt.datetime.now().isoformat(timespec="minutes"), "constraint": dict(lat=o["lat"], lon=o["lon"], start=w["start"], end=w["end"], body="moon", az=v["azimuth"], az_tol=v["azimuth_err"], alt=alt, phase=ph[0], phase_tol=ph[1], sun_alt=sun, hours=None), "measurement": None, "n_sky_only": len(R), "n_after_clues": n, "lunations": [[str(a) for a in g] for g in L], "candidates": R,
            "chance": {"expected_by_chance": round(len(inaz) * 2 * err / 360, 2), "basis": "a random angle for the pair"}, "years_searched": round(y, 2), "confidence": "no_match" if not n else "probable" if n <= 6 and len(L) <= 3 and v["azimuth_err"] <= 20 else "shortlist"}

def run(cid):
    draft = not (ROOT / f"casos/fichas/{cid}.json").exists(); (ROOT / "casos/borradores/res").mkdir(parents=True, exist_ok=True); OUT = ROOT / ("casos/borradores/res" if draft else "casos/resultados") / f"{cid}.json"
    c = json.load(open(ROOT / f"casos/{'borradores' if draft else 'fichas'}/{cid}.json"))
    if c.get("pair"): out = run_pair(c); OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False)); return out
    k, note = constraint(c); y = (dt.date.fromisoformat(k.end) - dt.date.fromisoformat(k.start)).days / 365.25; k.step_min = 2 if y <= 12 else 5
    e = Ephemeris(k.start, k.end, (k.body,)); N = search(k, e); best = {}
    for n in N:
        if n.date not in best or n.fit < best[n.date].fit: best[n.date] = n
    R = []
    for n in best.values(): yes, no = clue_ok(n.date, c.get("clues", [])); R.append({**n.__dict__, "clues_for": yes, "clues_against": no})
    keep = [r for r in R if not r["clues_against"]]
    L = lunations([type("n", (), r) for r in keep]); ind = any(q.get("independent") and q.get("supports") for q in c.get("clues", [])); n = len(keep)
    if (k.az is None and n > 40) or (k.az is not None and k.az_tol >= 45): conf = "undatable"  # no usable direction
    elif n == 0: conf = "no_match"
    elif (n == 1 or (len(L) == 1 and n <= 3)) and ind and c["site"]["certainty"] == "sure" and min(r["fit"] for r in keep) <= .5: conf = "secure" if n == 1 else "probable"
    elif min(r["fit"] for r in keep) > .8: conf = "shortlist"
    elif n <= 6 and len(L) <= 3: conf = "probable"
    elif n <= 20: conf = "shortlist"  # tightened 23 Dec 2026 12:15, was 40
    else: conf = "undatable"
    if k.az is None and conf in ("secure", "probable"): conf = "shortlist"  # 23 Dec 2026 12:30: without a direction any window of a month contains the painted phase
    if k.az is not None and k.az_tol > 20 and conf in ("secure", "probable"): conf = "shortlist"  # 23 Dec 2026 12:45: a loose direction never earns more than a shortlist
    rs = runs([r["date"] for r in keep])
    if conf == "undatable" and approximate(k, keep, rs): conf = "approximate"
    out = {"id": cid, "computed_at": dt.datetime.now().isoformat(timespec="minutes"), "constraint": {**k.__dict__}, "measurement": note[0] if note else None, "n_sky_only": len(R), "n_after_clues": n, "lunations": [[str(a) for a in g] for g in L],
           "runs": rs, "candidates": sorted(R, key=lambda r: (bool(r["clues_against"]), r["fit"])), "chance": by_chance(k, e), "years_searched": round(y, 2), "confidence": conf}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False)); return out

def line(i):
    try:
        r = run(i); n = r["n_after_clues"]; body = r["constraint"]["body"]; return f"{i:46s} {r['confidence']:11s} {body:5s} sky {r['n_sky_only']:4d} | with clues {n:4d} | chance {r['chance']['expected_by_chance']} | " + (", ".join(f"{q['date']} {q['lmt_mid']} ({q['fit']})" for q in r["candidates"][:5] if not q["clues_against"]) if n < 21 and body != "sun" else " / ".join(f"{a}..{b[5:]} ({k})" for a, b, k in r.get("runs", [])[:6]))
    except Exception as x: return f"{i} ERROR {type(x).__name__} {x}"
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(6) as ex:
        for t in ex.map(line, sys.argv[1:] or [p.stem for p in (ROOT / "casos/fichas").glob("*.json")]): print(t, flush=True)
