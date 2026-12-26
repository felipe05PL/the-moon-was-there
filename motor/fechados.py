"""Works dated to the day by the artist: labels frozen first (casos/fechados_a_ciegas.json), real Moon second."""
import json, math, pathlib, datetime as dt; from .coartada import night, rise_set
R = pathlib.Path(__file__).resolve().parents[1]
lit = lambda p: (1 - math.cos(math.radians(p))) / 2
NAME = lambda p: "new" if lit(p) < .03 else "full" if lit(p) > .97 else ("waxing " if p < 180 else "waning ") + ("crescent" if lit(p) < .4 else "half" if lit(p) < .6 else "gibbous")
def spans(R):
    out = []
    for x in R:
        if out and x["h"] - out[-1][1]["h"] < .3: out[-1][1] = x
        else: out.append([x, x])
    return out
def judge(kind, side, hours, date, lat, lon):
    ev = night(date, lat, lon, tuple(hours or (16, 31))); early = [] if hours else night((dt.date.fromisoformat(date) - dt.timedelta(days=1)).isoformat(), lat, lon, (24, 31)); lim = -6 if kind == "moonlight" else 4
    best = None
    for R_ in ((early, ev) if side in ("left", "waning") else (ev, early)):   # a waning crescent is seen on the morning of the written day
        A = [x for x in R_ if x["alt"] > 1 and x["sun_alt"] < lim]
        if not A: continue
        p = A[len(A) // 2]["phase"]; I, wax = lit(p), p < 180; up = len(A) / 6
        c = {"phase": {"moonlight": I >= .35, "round": I >= .75, "gibbous": .6 <= I <= .97, "half": .3 <= I <= .7, "crescent": .01 <= I <= .4}[kind], "side": side is None or wax == (side in ("right", "waxing")), "up": up >= (1 if kind == "moonlight" else .2)}
        r = dict(phase=p, lit=I, checks=c, ok=all(c.values()), from_=A[0]["lmt"], to=A[-1]["lmt"], alt=max(x["alt"] for x in A), u=A[len(A) // 2]["u"])
        if best is None or r["ok"] > best["ok"]: best = r
    if best is None: p = ev[len(ev) // 3]["phase"]; best = dict(phase=p, lit=lit(p), checks={"up": False}, ok=False, from_=None, to=None, alt=None)
    return best
def sky_text(q, lat, lon, down):
    """What the real Moon did: phase, share lit, true rise and set (not the limits of the tested hours)."""
    t = f"{NAME(q['phase'])}, {q['lit']:.0%} lit"
    if not q["from_"]: return t + "; " + down
    if q["lit"] < .03: return t
    r, s = rise_set(q["u"], lat, lon); return t + (f"; up from {r} to {s}" if r and s else "")
def main():
    F = json.load(open(R / "casos/fechados_a_ciegas.json")); L = json.load(open(R / "casos/investigacion/fechados_por_el_autor.json")); L = L if isinstance(L, list) else L.get("works") or list(L.values())[0]; L2 = json.load(open(R / "casos/investigacion/fechados_por_el_autor_2.json")); L += L2 if isinstance(L2, list) else L2["works"]; L += json.load(open(R / "casos/investigacion/fechados_por_el_autor_3.json")); L += json.load(open(R / "casos/investigacion/fechados_por_el_autor_4.json")); L += json.load(open(R / "casos/investigacion/fechados_por_el_autor_5.json")); L += json.load(open(R / "casos/investigacion/fechados_por_el_autor_6.json")); L += json.load(open(R / "casos/investigacion/fechados_por_el_autor_7.json")) + json.load(open(R / "casos/investigacion/fechados_por_el_autor_8.json")) + json.load(open(R / "casos/investigacion/fechados_por_el_autor_9.json")); D = {r["id"]: r for r in L}; out = []
    for i, k, side, h, text in F["works"] + F.get("works_2", []) + F.get("works_3", []) + F.get("works_4", []) + F.get("works_5", []) + F.get("works_6", []) + F.get("works_7", []) + F.get("works_8", []) + F.get("works_9", []):
        r = D[i]; la, lo = (r["lat"], r["lon"]) if r.get("lat") is not None else (51.05, 13.74); q = judge(k, side, h, r["date_iso"], la, lo)
        # share of all nights that would pass the same test: how easy is it?
        n = [judge(k, side, h or (16, 31), (dt.date.fromisoformat(r["date_iso"]) + dt.timedelta(days=d)).isoformat(), la, lo)["ok"] for d in range(1, 60, 4)]
        out.append(dict(id=i, title=r["title"], artist=r["artist"], date=r["date_iso"], place=r["place"], page=r["page_url"], museum=r["museum"], kind=k, side=side, painted_text=text, real_phase=q["phase"], real_text=sky_text(q, la, lo, "not up in the dark"), verdict="agrees" if q["ok"] else "contradicts", failed=[a for a, b in q["checks"].items() if not b], easy=round(sum(n) / len(n), 2), source="dated by the artist", basis=r["date_basis"], inscription=r.get("inscription_text"), local_image=r.get("local_image"), licence=r.get("licence"), hour=r.get("hour_if_given")))
        print("OK " if q["ok"] else "NO ", r["date_iso"], i[:42].ljust(42), k, "|", out[-1]["real_text"], out[-1]["failed"], "azar", out[-1]["easy"])
    json.dump(out, open(R / "casos/fechados_resultado.json", "w"), indent=1, ensure_ascii=False); s = sum(o["verdict"] == "agrees" for o in out); print(s, "/", len(out), "esperado por azar", round(sum(o["easy"] for o in out), 1))
def events():
    F = json.load(open(R / "casos/sucesos_a_ciegas.json")); L = json.load(open(R / "casos/investigacion/sucesos.json")); L = L if isinstance(L, list) else list(L.values())[0]; D = {r["id"]: r for r in L}; out = []
    for i, k, side, h, text in F["works"]:
        r = D[i]; a = dt.date.fromisoformat(r["event_date_iso"]); b = dt.date.fromisoformat(r.get("event_date_end_iso") or r["event_date_iso"]); days = [(a + dt.timedelta(days=n)).isoformat() for n in range((b - a).days + 1)] if "range" in r["date_precision"] else [a.isoformat()]
        Q = [(judge(k, side, h, d, r["lat"], r["lon"]), d) for d in days]; q, d = max(Q, key=lambda x: x[0]["ok"]); n = [judge(k, side, h, (a + dt.timedelta(days=m)).isoformat(), r["lat"], r["lon"])["ok"] for m in range(5, 64, 4)]
        out.append(dict(id=i, title=r["title"], artist=r["artist"], date=d, dates=days, place=r["place"], page=r["page_url"], commons_file=r["commons_file"], museum=r["museum"], kind=k, painted_text=text, real_phase=q["phase"], real_text=sky_text(q, r["lat"], r["lon"], "below the horizon"), verdict="agrees" if q["ok"] else "contradicts", failed=[x for x, y in q["checks"].items() if not y], easy=round(sum(n) / len(n), 2), event=r["event"], present=r["painter_was_present"], year_painted=r["year_painted"], alt=q["alt"], side=side, local_image=r["local_image"], licence=r["licence"]))
        print("OK " if q["ok"] else "NO ", d, i[:34].ljust(34), k, side or "", "|", out[-1]["real_text"], out[-1]["failed"], "azar", out[-1]["easy"], "|", out[-1]["present"])
    json.dump(out, open(R / "casos/sucesos_resultado.json", "w"), indent=1, ensure_ascii=False); print(sum(o["verdict"] == "agrees" for o in out), "/", len(out), "esperado por azar", round(sum(o["easy"] for o in out), 1))
if __name__ == "__main__": main(); events()
