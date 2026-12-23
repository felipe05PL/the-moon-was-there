"""Pictures that claim an exact day -> what the Moon really did. casos/juramento.json (inputs) -> casos/coartadas.json."""
import json, pathlib; from .coartada import alibi, chance_of_passing
R = pathlib.Path(__file__).resolve().parents[1]; C = {"full": 180, "gibbous": 135, "half": 90, "crescent": 45}
def text(a):
    n = f'{a["phase_name"]}, {round(100*a["illuminated"])}% lit'; return n + (f'; up from {a["visible_from"]} to {a["visible_to"]}, at most {round(a["max_alt"])}° high' if a["moon_up"] else "; below the horizon")
def main():
    out = []
    for r in json.load(open(R / "casos/juramento.json")):
        p = r["painted"]; a = alibi(r["date"], r["lat"], r["lon"], tuple(r.get("hours", (17, 31))), p); c = C.get(p.get("phase")); w = p.get("waning", a["phase_deg"] > 180 if p.get("lit") not in ("left", "right") else p["lit"] == "left")
        try: ch = chance_of_passing(r["lat"], r["lon"], p, tuple(r.get("hours", (17, 31))), r["date"])
        except Exception as e: ch = None
        v = a["verdict"]; failed = [k for k, ok in a["checks"].items() if not ok]
        out.append({**{k: r.get(k) for k in ("id", "title", "artist", "date", "place", "page", "kind", "claim", "claim_source", "note")}, "painted_text": r["painted_text"], "painted_phase": None if c is None else (360 - c if w else c), "real_phase": a["phase_deg"], "real_text": text(a), "verdict": v, "failed": failed, "checks": a["checks"], "chance_of_passing": ch, "matching_window": a.get("matching_window")})
        print(r["date"], r["title"][:40], "|", r["painted_text"][:40], "|", text(a), "|", v, failed, ch)
    json.dump(out, open(R / "casos/coartadas.json", "w"), indent=1, ensure_ascii=False)
if __name__ == "__main__": main()
