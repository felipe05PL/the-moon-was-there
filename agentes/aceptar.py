"""Turns reviewed drafts into case files. ok(draft_id, **changes): nested dicts are merged, lists replaced, `add_weak` appended. Then the engine runs on them."""
import json, pathlib, subprocess, sys
R = pathlib.Path(__file__).resolve().parents[1]; DONE = []
def merge(a, b):
    for k, v in b.items():
        if isinstance(v, dict) and isinstance(a.get(k), dict): merge(a[k], v)
        else: a[k] = v
    return a
def ok(d, add_weak=(), add_clues=(), drop_clues=(), **ch):
    c = json.load(open(R / f"casos/borradores/{d}.json")); n = c.pop("neon", None); m = c.pop("measured", None); c.pop("same_canvas", None)
    if ch.get("id"): c["id"] = ch["id"]
    merge(c, ch); c["clues"] = [q for i, q in enumerate(c["clues"]) if i not in drop_clues] + list(add_clues); c["weak_points"] = [w for w in c["weak_points"]][:4] + list(add_weak)
    if c.get("site", {}).get("observer") and c["site"]["observer"].get("lat") is None: c["site"].pop("observer")   # place not found: say nothing
    for q in c["clues"]: q.setdefault("independent", True)
    c["researched_by"] = ("Claude Sonnet" if str(c.get("source_batch", "")).startswith(("S", "T", "U", "V", "W", "X")) else "Gemini Neon") + " (place, documents and first measurement), checked by Claude Opus"
    if c.get("image", {}).get("credit", "").startswith("via"): c["image"]["credit"] = "V" + c["image"]["credit"][1:]
    (R / f"casos/fichas/{c['id']}.json").write_text(json.dumps(c, indent=1, ensure_ascii=False)); (DONE.append(c["id"]) if c["category"] != "impossible" else (R / f"casos/resultados/{c['id']}.json").unlink(missing_ok=True)); return c["id"]
def run():
    """Optional words on the command line: compute only the cases whose id contains one of them."""
    DONE[:] = [d for d in DONE if not sys.argv[1:] or any(w in d for w in sys.argv[1:])]
    if not DONE: return   # with no ids, motor.fechar would compute every case again
    print(subprocess.run([str(R / ".venv/bin/python"), "-m", "motor.fechar", *DONE], capture_output=True, text=True, cwd=R).stdout)
