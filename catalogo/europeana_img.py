"""Keeps paintings, drawings and prints from Europeana that we have not seen, and fetches their pictures (one request at a time per server)."""
import json,re,pathlib,time,io,sys,unicodedata,requests,collections,urllib.parse as U,concurrent.futures as F
from PIL import Image
R=pathlib.Path(__file__).resolve().parents[1]; L=json.load(open(R/"datos/museos/pal_europeana.json"))
N=lambda s:re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFKD",str(s or "").lower())); K=lambda a,t:N(a)[-7:]+"|"+N(t)[:16]
vis=set()
for f in (R/"datos/hojas").glob("*/*.tsv"):
    for l in open(f): q=l.rstrip("\n").split("\t"); vis.add(N(q[2])[:16]+"|"+N(q[3])[-7:] if len(q)>3 else "")
ART=re.compile(r"paint|drawing|print|graphic|etching|engraving|lithogra|watercolou?r|woodcut|aquatint|gouache|pastel|oil|gemälde|zeichnung|druck|grafik|maleri|måleri|teckning|tegning|kunstwerk|dipint|disegn|obraz|grafika|visual art|works of art",re.I)
BAD=re.compile(r"photograph(?!ic print)|fotograf|negativ|postcard|herbarium|specimen|newspaper|manuscript|poster|film|stereo|glass plate|clothing|sheet music|book|archiv",re.I)
MB=re.compile(r"Life Sciences|Library|Archive|Archaeolog|Naturalis|Fotothek|Botanic|Science|Galliera|War Museum|Railway|Ethnograph|Heritage Agency|Biblio|Universit",re.I)
X=[]
for x in L:
    t=x["title"] or x["title_en"]; y=[int(v) for v in re.findall(r"\b1[4-9]\d\d\b",x["date"]+" "+x["desc"][:60])]
    if MB.search(x["museum"]) or (BAD.search(x["type"]) and not re.search("paint|drawing|etching|lithogra|engraving",x["type"],re.I)) or (not ART.search(x["type"])) or (y and min(y)>1945): continue
    if N(t)[:16]+"|"+N(x["artist"])[-7:] in vis or not (x["img"] or x["prev"]): continue
    x["y0"],x["y1"]=(min(y),max(y)) if y else (None,None); X.append(x)
X=list({(N(x["title"])[:30],N(x["artist"])[-8:],x["museum"]):x for x in X}.values())
print(len(X),"new;",collections.Counter(x["museum"] for x in X).most_common(25),flush=True)
if len(sys.argv)<2: sys.exit()
D=R/"datos/img/pal"; H=collections.defaultdict(list)
for x in X: H[U.urlsplit(x["img"]).netloc].append(x)
S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"
def host(h):
    ok=th=0; dead=0
    for x in H[h]:
        o=D/f"{x['id']}.jpg"
        if o.exists(): ok+=1; continue
        for u in ([x["img"]] if dead<3 and x["img"] else [])+([re.sub(r"size=w\d+","size=w400",x["prev"])] if x["prev"] else []):
            try:
                r=S.get(u,timeout=30); time.sleep(1.2 if u==x["img"] else .3); im=Image.open(io.BytesIO(r.content)).convert("RGB"); im.thumbnail((1200,1200)); im.save(o,quality=90); x["got"]="museum" if u==x["img"] else "thumb"; ok+=1; th+=u!=x["img"]; break
            except Exception: dead+=u==x["img"]
    return h,len(H[h]),ok,th
with F.ThreadPoolExecutor(12) as p:
    for r in p.map(host,H): print(r,flush=True)
G=[x for x in X if (D/f"{x['id']}.jpg").exists()]; json.dump({x["id"]:dict(id=x["id"],museum=x["museum"],title=x["title"] or x["title_en"],artist=x["artist"],y0=x["y0"],y1=x["y1"],date=x["date"],medium=x["type"][:80],img=x["img"],page=x["page"],desc=x["desc"],lic=x["lic"]) for x in G},open(R/"datos/museos/pal_eu.json","w"),ensure_ascii=False); print("FIN",len(G))
