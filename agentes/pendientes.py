"""Triaged works nobody has researched yet, best first. Usage: python -m agentes.pendientes <min place> <min score> [body regex]"""
import sys,glob,re,json,unicodedata,pandas as pd,pathlib
R=pathlib.Path(__file__).resolve().parents[1]
def table():
    e=pd.read_parquet(R/"datos/etiquetas.parquet"); done=set()
    for g in ("casos/fichas/*.json","agentes/neon/*.in.json","casos/borradores/*.json","casos/noches/*.json"):
        for f in glob.glob(str(R/g)): done|=set(re.findall(r"\b(?:Q\d{4,}|(?:met|nga|cma|aic|saam|mia|rijks)\w+)\b",open(f).read()))
    txt="\n".join(open(f).read() for g in ("casos/fichas/*.json","agentes/neon/*.in.json","casos/borradores/*.json","casos/noches/*.json","casos/investigacion/*.json","casos/efemerides.json","casos/aceptados*.py") for f in glob.glob(str(R/g)))
    # any other id counts as done when it is quoted anywhere (Church sheets: also by accession number, 1917-4-1092)
    seen=lambda i: i in txt or (i.startswith("sichndm_1917") and re.search(r"1917-4-0*"+re.sub(r"^sichndm_19174","",i)+r"\b",txt) is not None)
    x=e[~e.id.isin(done)&~e.id.map(seen)].copy(); c=["p","y0","y1","title","title_alt","artist","museum","place","artist_fame","inv"]
    a=pd.concat([pd.read_parquet(R/f"datos/{f}.parquet")[c] for f in ("ampliacion","universo","catalogo")]).drop_duplicates("p").rename(columns={"p":"id","title":"t2","artist":"a2","place":"lugar"})
    x=x.merge(a,on="id",how="left"); x["y"]=x.date.astype(str); x["span"]=x.y1-x.y0
    N=lambda t:re.sub(r"[^a-z0-9]+"," ",unicodedata.normalize("NFKD",str(t or "")).encode("ascii","ignore").decode().lower()).strip()
    W=set("the a an of at in on by and from with de la le les du der die das im near view moonlight moon night sunset sunrise evening moonlit".split())
    K={}
    for f in glob.glob(str(R/"casos/fichas/*.json"))+glob.glob(str(R/"casos/borradores/*.json")):
        try: o=json.load(open(f))
        except Exception: continue
        a=N(o.get("artist")).split(); K.setdefault(a[-1] if a else "",[]).append(set(N(o.get("title")+" "+pathlib.Path(f).stem).split())-W)
    def dup(r):
        a=N(r.artist if isinstance(r.artist,str) else r.a2).split(); k=set(N(r.title).split())-W-set(a)
        return any(k and len(k&t)>=max(1,.6*len(k)) for t in K.get(a[-1] if a else "",[]))
    x["dup"]=[dup(r) for r in x.itertuples()]
    return x
if __name__=="__main__":
    x=table(); x=x[~x.dup]; x=x[(x.place>=int(sys.argv[1]))&(x.score>=int(sys.argv[2]))]
    if len(sys.argv)>3: x=x[x.body.str.contains(sys.argv[3])]
    x=x.sort_values(["place","score","artist_fame"],ascending=False); print(len(x))
    for r in x.itertuples(): print(f"{r.id}|{r.body[:9]}|{r.phase[:4]}|{r.place}{r.score}|{(r.artist or '')[:24]}|{(r.title or r.title_alt or '')[:60]}|{r.y[:9]}|{'' if pd.isna(r.span) else int(r.span)}|{r.why[:85]}")
