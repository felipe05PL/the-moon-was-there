"""Counts for the home page: images scored so far, without portraits, still lifes and the like (by genre or title). Rewrites the first number of web/funnel.json."""
import sys,json,glob,pandas as pd; sys.path.insert(0,"catalogo"); sys.path.insert(0,".")
import con_cielo as k
R=lambda f:pd.read_parquet(f"datos/{f}.parquet")
lab=set(R("etiquetas").id); m=R("wikiart_meta")[["id","title","genre"]]; w=m[m.id.isin(set(R("puntos_wikiart").id))]
mu=pd.concat([pd.DataFrame(json.load(open(f))) for f in glob.glob("datos/museos/*.json")],ignore_index=True)
print("columnas museos:",list(mu.columns)); mu=mu.drop_duplicates("id"); mu=mu[mu.id.isin(set(R("puntos_museos").id))]
mu=mu.assign(genre=mu["genre"] if "genre" in mu else "")[["id","title","genre"]]
co=k.g[k.g.p.isin(set(R("puntos_commons").id))][["p","title","genre"]].rename(columns={"p":"id"})
tot=0
for n,d,N in (("wikiart",w,len(R("puntos_wikiart"))),("museos",mu,len(R("puntos_museos"))),("commons",co,len(R("puntos_commons")))):
    g=d.genre.fillna("").astype(str).str.lower(); t=d.title.fillna("").astype(str).str.lower()
    bad=~g.str.contains(k.LAND)&(g.str.contains(k.NO_G)|t.str.contains(k.NO_T))&~d.id.isin(lab)
    print(n,"imagenes",N,"con titulo",len(d),"fuera",int(bad.sum()),"| ejemplos fuera:",d[bad].title.astype(str).str[:30].sample(min(4,int(bad.sum())),random_state=1).tolist() if bad.any() else []); tot+=N-int(bad.sum())
    if n=="museos": print("  quedan:",d[~bad].title.astype(str).str[:34].sample(14,random_state=3).tolist())
print("TOTAL",tot)
F=json.load(open("web/funnel.json")); F[0][0]=f"{tot:,}"; json.dump(F,open("web/funnel.json","w"),indent=1,ensure_ascii=False)
