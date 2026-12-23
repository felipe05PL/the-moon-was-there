"""Contact sheet of drafts for a human look: ring = body, lines = horizon and landmarks. Usage: python -m agentes.hoja_revision out.jpg id [id...]"""
import json, sys, pathlib
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[1]; W, H, N = 620, 470, 3; I = sys.argv[2:]; S = Image.new("RGB", (W * N, H * -(-len(I) // N)), "#1c1c1c"); d = ImageDraw.Draw(S); F = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)
for i, cid in enumerate(I):
    p = R / f"casos/borradores/{cid}.json"; c = json.load(open(p if p.exists() else R / f"casos/fichas/{cid}.json")); v = c["view"]; im = Image.open(R / c["image"]["local"]).convert("RGB"); w, h = im.size; k = min((W - 8) / w, (H - 40) / h); im = im.resize((int(w * k), int(h * k))); x0, y0 = (i % N) * W, (i // N) * H; S.paste(im, (x0, y0 + 36)); X = lambda x: x0 + x / v["size"][0] * im.width; Y = lambda y: y0 + 36 + y / v["size"][1] * im.height
    d.text((x0 + 4, y0 + 3), cid, fill="white", font=F); d.text((x0 + 4, y0 + 18), f"{c['sky'].get('phase') or c['sky']['body']} az {v.get('azimuth')}±{v.get('azimuth_err')} alt {v.get('altitude')} | {c['site']['certainty']} | aspect {v['size'][0]/v['size'][1]:.2f} vs {w/h:.2f}", fill="#f3dc9a", font=F)
    if v.get("target"): a, b = X(v["target"]["x"]), Y(v["target"]["y"]); d.ellipse([a - 13, b - 13, a + 13, b + 13], outline="#00ffcc", width=2)
    if v.get("horizon_y"): d.line([(x0, Y(v["horizon_y"])), (x0 + im.width, Y(v["horizon_y"]))], fill="#ff5555")
    for m in (v.get("landmarks") or v.get("landmarks_used") or []): a = X(m["x"]); b = Y(m.get("y") or v["size"][1] * .5); d.line([(a, b - 8), (a, b + 8)], fill="#ffcc00", width=2); d.text((a + 3, b - 14), m["name"][:20], fill="#ffcc00", font=F)
S.save(sys.argv[1], quality=82)
