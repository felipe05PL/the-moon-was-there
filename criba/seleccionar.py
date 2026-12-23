"""Une fuentes, quita duplicados y elige qué se mira en hojas de contactos. Salida: datos/candidatos.parquet"""
import pandas as pd,numpy as np,json,glob,re,pathlib,sys
sys.path.insert(0,"catalogo")
w=pd.read_parquet("datos/wikiart_meta.parquet")[["id","title","artist","date","y","qid","genre","artist_fame","born","died"]]
m=pd.concat([pd.DataFrame(json.load(open(f))) for f in glob.glob("datos/museos/*.json")],ignore_index=True); m["y"]=pd.to_numeric(m.y1,errors="coerce"); m["qid"]=m.wd
A=[]
for t,meta in (("wikiart",w),("museos",m)):
    p=pd.read_parquet(f"datos/puntos_{t}.parquet"); A.append(p.merge(meta,on="id",how="left"))
d=pd.concat(A,ignore_index=True)
KW=r"\bmoon|moonl|\blune\b|nocturne|\bmaan|starry|starlight|evening star|\bcomet|eclipse|meteor|crescent"
d["kw"]=(d.title.fillna("")+" "+d.get("desc",pd.Series(index=d.index,dtype=object)).fillna("")).str.contains(KW,case=False,regex=True)
d["s"]=np.maximum.reduce([d.m_luna,d.m_est-.005,d.m_sol-.02])
d=d[~d.artist.fillna("").str.contains(r"Hiroshi|Hokusai|Hasui|Yoshitoshi|Hiroaki|Koson|Shotei|Utamaro|Eyvind Earle|Roerich",case=False)]
cut=float(sys.argv[1]) if len(sys.argv)>1 else .0
c=d[(d.s>cut)|d.kw].sort_values("s",ascending=False); c=c[["id","title","artist","date","y","qid","genre","artist_fame","s","kw","museum"]].copy(); c[["id","title","artist","date","qid","genre","museum"]]=c[["id","title","artist","date","qid","genre","museum"]].fillna("").astype(str); c.to_parquet("datos/candidatos.parquet")
print("total puntuados",len(d),"| candidatos",len(c),"| por palabra",c.kw.sum()); k=d[d.kw]; print("de los que llevan luna en el título/descr., superan corte:",round((k.s>cut).mean(),2)); print(np.histogram(d.s,bins=[-1,-.04,-.02,-.01,0,.01,.02,.03,.05,1]))
