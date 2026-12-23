"""Numbered copies and contact sheets without titles, for a reader who must not know which night it is. python casos/noches/hojas.py <out_dir> <first> <last> ..."""
import json, pathlib, random, sys
from PIL import Image, ImageDraw, ImageFont
R = pathlib.Path(__file__).resolve().parents[2]; O = pathlib.Path(sys.argv[1]); O.mkdir(parents=True, exist_ok=True); K = O.parent / "clave.json"
key = json.load(open(K)) if K.exists() else {}; have = set(key.values()); P = [p for p in json.load(open(R / "casos/noches/cuadros.json")) if p["event"] and p["id"] not in have]
P = [p for p in P if (R / f"datos/img/500/{p['id'][-2:]}/{p['id']}.jpg").exists() or (R / f"datos/img/1280/{p['id'][-2:]}/{p['id']}.jpg").exists()]; random.Random(7).shuffle(P); new = []
for p in P:
    n = f"{len(key) + 1:03d}"; f = next(f for f in (R / f"datos/img/1280/{p['id'][-2:]}/{p['id']}.jpg", R / f"datos/img/500/{p['id'][-2:]}/{p['id']}.jpg") if f.exists())
    try: a = Image.open(f).convert("RGB")
    except Exception: continue
    a.thumbnail((1280, 1280)); a.save(O / f"{n}.jpg", quality=90); key[n] = p["id"]; new.append(n)
K.write_text(json.dumps(key)); F = ImageFont.load_default(26)
for i in range(0, len(new), 6):
    S = Image.new("RGB", (1560, 1120), (24, 24, 24)); d = ImageDraw.Draw(S)
    for j, n in enumerate(new[i:i + 6]):
        a = Image.open(O / f"{n}.jpg"); a.thumbnail((510, 520)); x, y = (j % 3) * 520 + 5, (j // 3) * 560 + 32; S.paste(a, (x, y)); d.text((x, y - 30), n, fill=(255, 220, 120), font=F)
    S.save(O / f"sheet_{new[i]}.jpg", quality=88)
print(len(new), "pictures", len(range(0, len(new), 6)), "sheets")
