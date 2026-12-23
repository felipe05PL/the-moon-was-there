"""Famous nights: what Moon did each painter hang over an event whose night we know, and which Moon was there?
Inputs: casos/noches/cuadros.json (title -> event), lectura.json (what a reader who knew neither the event nor the Moon saw on the canvas), sucesos_*.json (day, hours, place, sources).
Same rules as motor/fechados.py, frozen before any of these Moons was computed."""
import datetime as dt, glob, json, pathlib
from .coartada import night; from .fechados import judge, sky_text, lit
R = pathlib.Path(__file__).resolve().parents[1]; N = R / "casos/noches"; H = lambda s: int(s[:2]) + int(s[3:5]) / 60
# left out before their Moons were computed: no day known (Vesuvius 1774, Dam 1834), or a day that no source supports (Notre-Dame 1848, aurora 1838)
OUT = {"vesuvius-1774", "dam-1834", "notre-dame-1848", "aurora-1838"}
# Left out by hand. Titles that give only the year of an eruption that lasted for weeks: Wright of Derby 1771, Dahl 1820. Titles matched to the wrong event: Sonne's Dybbøl of 1848, Gow's House of Commons of 1629, Gow's Zeppelin over London in 1915, the Dam in 1945.
NOT_ONE_NIGHT = {"Q111721269", "Q4198385", "Q126489570", "Q119123419", "Q119174952", "Q17341569"}
def main():
    E = {e["event"]: e for f in sorted(glob.glob(str(N / "sucesos_*.json"))) for e in json.load(open(f))}
    if "copenhagen-1807-a" in E: E["copenhagen-1807"] = {**E["copenhagen-1807-a"], "event": "copenhagen-1807", "name": "Bombardment of Copenhagen", "dates": ["1807-09-02", "1807-09-03", "1807-09-04"]}
    P = {p["id"]: p for p in json.load(open(N / "cuadros.json"))}; L = json.load(open(N / "lectura.json"))["labels"]; out = {}; score = []
    for q, l in L.items():
        p = P.get(q); e = E.get(p and p["event"])
        if not e or q in NOT_ONE_NIGHT or e["event"] in OUT or not e.get("date") or l["scene"] in ("day", "interior"): continue
        kind = l["shape"] if l["moon"] == "disc" else "moonlight" if l["moon"] == "hidden" else None; side = l.get("lit_side") if kind in ("crescent", "half", "gibbous") else None; h = (H(e["scene_from"]), max(H(e["scene_to"]), H(e["scene_from"]) + 1)); days = e.get("dates") or [e["date"]]
        ev = next(((judge(kind or "moonlight", side, h, d, e["lat"], e["lon"]), d) for d in days if judge(kind or "moonlight", side, h, d, e["lat"], e["lon"])["ok"]), None) or (judge(kind or "moonlight", side, h, days[0], e["lat"], e["lon"]), days[0]); r, d = ev
        up = [x for x in night(d, e["lat"], e["lon"], h) if x["alt"] > 1 and x["sun_alt"] < 4]
        x = dict(id=q, title=p["title"], artist=p["artist"], year=p["year"], museum=p["museum"], commons_file=p["commons_file"], kind=kind, side=side, painted_text=l["text"], confidence=l["confidence"], scene=l["scene"])
        if kind:
            n = [judge(kind, side, h, (dt.date.fromisoformat(d) + dt.timedelta(days=m)).isoformat(), e["lat"], e["lon"])["ok"] for m in range(5, 64, 4)]
            x |= dict(verdict="agrees" if r["ok"] else "contradicts", failed=[k for k, v in r["checks"].items() if not v], easy=round(sum(n) / len(n), 2)); score.append(x)
        else: x |= dict(verdict="no moon painted")
        g = out.setdefault(e["event"], dict(event=e["event"], name=e["name"], date=d, dates=days, date_original=e.get("date_original"), place=e["place"], lat=e["lat"], lon=e["lon"], hours=[e["scene_from"], e["scene_to"]], hours_certainty=e["hours_certainty"], story=e["story"], testimony=e.get("moon_testimony"), weather=e.get("weather"), sources=e["sources"], real_phase=r["phase"], real_text=sky_text(r, e["lat"], e["lon"], "below the horizon during the scene"), real_up_hours=round(len(up) / 6, 1), real_alt=max((u["alt"] for u in up), default=None), paintings=[])); g["paintings"].append(x)
    out = sorted(out.values(), key=lambda g: g["date"]); (N / "noches.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for g in out: print(g["date"], g["event"].ljust(22), g["real_text"], "|", ", ".join(f"{(x['artist'] or '?').split()[-1]}:{x['kind']}{'/' + x['side'] if x['side'] else ''}={'SI' if x['verdict'] == 'agrees' else 'NO' if x['verdict'] == 'contradicts' else '-'}" for x in g["paintings"]))
    print(sum(x["verdict"] == "agrees" for x in score), "/", len(score), "por azar", round(sum(x["easy"] for x in score), 1))
if __name__ == "__main__": main()
