"""Lockwood de Forest wrote the day on many of his oil sketches. This lists the dated ones shown by the Sullivan Goss gallery (robots.txt allows every path). Reads titles and dates only; pictures are looked at but not published.
.venv/bin/python catalogo/deforest.py -> datos/raw/deforest/lista.json"""
import html, json, pathlib, re, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
D = pathlib.Path("datos/raw/deforest"); B = "https://www.sullivangoss.com"; UA = {"User-Agent": "Mozilla/5.0 (compatible; art-history-research/1.0)"}
def get(u):
    f = D / (re.sub(r"\W+", "_", u[len(B):]) + ".html")
    if not f.exists():
        try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()); time.sleep(.5)
        except Exception as e: print("fail", u, e); return ""
    return f.read_text(errors="ignore")
L = sorted({u for u in re.findall(r"<loc>([^<]+)", get(B + "/sitemap.xml")) if re.search(r"/(artworks|artists|exhibitions)/[^<]*(de-forest|40-days|moonlight)", u)})
with ThreadPoolExecutor(3) as p: T = dict(zip(L, p.map(get, L)))
O = {}
for u, t in T.items():
    for alt, src in re.findall(r"""<img[^>]*?alt=['"]([^'"]*)['"][^>]*?src=['"]([^'"]+)['"]""", t):
        a = re.sub(r"\s+", " ", html.unescape(alt)).strip()
        if "FOREST" in a.upper(): k = re.sub(r"(?i)^lockwood de forest\s*(\([^)]*\))?,?\s*", "", a); O.setdefault(k, dict(title=k, img=re.sub(r"/w_\d+[^/]*/", "/w_700/", src), page=u))
json.dump(O, open(D / "lista.json", "w"), indent=1, ensure_ascii=False); M = r"(?i)\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+\d{1,2}\b"
print(len(L), len(O)); [print("-", k[:130]) for k in O if re.search(M, k)]; print("sin dia:", sum(not re.search(M, k) for k in O))
