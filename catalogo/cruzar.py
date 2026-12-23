"""Cruza WikiArt y fichas de museos con Wikidata por pintor + título. Salida: datos/wikiart_meta.parquet"""
import pandas as pd,re,unicodedata,glob,difflib,json,pathlib
def n(s): s=unicodedata.normalize("NFKD",str(s)).encode("ascii","ignore").decode().lower(); return re.sub(r"[^a-z0-9 ]+"," ",s)
STOP=set("the a an of at in on and to from with le la les de du des et der die das im am und van het een il lo by near view".split())
def tk(s): return [w for w in n(s).split() if w not in STOP]
L=[]
for f in sorted(glob.glob("datos/wikiart/*.parquet")):
    d=pd.read_parquet(f,columns=["title","artist","date","genre","style"]); d["id"]=[f"wa{pathlib.Path(f).stem}_{i}" for i in range(len(d))]; L.append(d)
w=pd.concat(L,ignore_index=True); w["y"]=pd.to_numeric(w.date.astype(str).str.extract(r"(1[3-9]\d\d|20\d\d)")[0],errors="coerce")
g=pd.read_parquet("datos/catalogo.parquet")
ALI={"kuindzhi":"arkhip","aivazovsky":"ivan"}
def ak(s): t=[x for x in n(s).split() if x not in("the","elder","younger","jr","sr","sir","de","van","der","von","di")]; return (t[0][:1]+" "+t[-1]) if t else ""
g["ak"]=g.artist.map(ak); by={k:v for k,v in g.groupby("ak")}; info=g.drop_duplicates("ak").set_index("ak")[["born","died","artist_fame"]]
idx={}
for k,v in by.items():
    I={}
    for p,t,a,y,fa in zip(v.p,v.title,v.title_alt,v.y0,v.fame): I.setdefault(" ".join(tk(t)),[]).append((p,y,fa)); a and I.setdefault(" ".join(tk(a)),[]).append((p,y,fa))
    idx[k]=I
out=[];
for i,t,a,y in zip(w.id,w.title,w.artist,w.y):
    I=idx.get(ak(a)); q=None;sc=0
    if I:
        k=" ".join(tk(t)); c=I.get(k); sc=1.0
        if not c and k:
            m=difflib.get_close_matches(k,I.keys(),1,.86); 
            if m: c=I[m[0]]; sc=.8
        if c:
            c=sorted(c,key=lambda r:(abs((r[1] or 0)-y) if y==y else 0,-r[2])); d=abs(c[0][1]-y) if y==y and c[0][1]==c[0][1] else 0
            if d<=6: q=c[0][0]
            else: sc=0
        else: sc=0
    out.append((q,sc))
w["qid"]=[o[0] for o in out]; w["match"]=[o[1] for o in out]; w["ak"]=w.artist.map(ak); w=w.join(info,on="ak")
w.to_parquet("datos/wikiart_meta.parquet"); print(len(w),"con QID",w.qid.notna().sum(),"| 1500-1945:",((w.y>=1500)&(w.y<=1945)).sum(),"| pintor conocido en WD",w.born.notna().sum())
