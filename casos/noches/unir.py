"""Joins the two blind readers. A label counts only when both say the same; otherwise the picture is left out. python casos/noches/unir.py <dir with clave.json and lector1_*.json, lector2_*.json>"""
import glob, json, pathlib, sys
R = pathlib.Path(__file__).resolve().parents[2]; D = pathlib.Path(sys.argv[1]); K = json.load(open(D / "clave.json")); F = R / "casos/noches/lectura.json"
A, B = ({x["n"]: x for f in sorted(glob.glob(str(D / f"lector{i}_*.json"))) for x in json.load(open(f))} for i in (1, 2)); out, odd = {}, []
for n, q in sorted(K.items()):
    a, b = A.get(n), B.get(n)
    if not a or not b: continue
    same = a["moon"] == b["moon"] and a["shape"] == b["shape"] and a["moon"] != "unclear"
    if not same: odd.append((n, q, a["moon"], a["shape"], b["moon"], b["shape"])); continue
    side = a.get("lit_side") if a.get("lit_side") == b.get("lit_side") else None; rank = ["weak", "probable", "sure"]
    scene = a["scene"] if a["scene"] == b["scene"] else ("night" if a["moon"] in ("disc", "hidden") else "unclear")
    out[q] = dict(scene=scene, moon=a["moon"], shape=a["shape"], lit_side=side, where=b["where"], text=b["text"] if a["moon"] != "none" else "No Moon in the picture", confidence=min(a["confidence"], b["confidence"], key=rank.index), number=n)
F.write_text(json.dumps({"how": "Two AI readers (Claude Sonnet and Claude Opus) described the sky of numbered pictures without titles, dates or events. Only labels on which both agree are used.", "disagreements": odd, "labels": out}, indent=1, ensure_ascii=False)); print(len(out), "agreed;", "different:", odd)
