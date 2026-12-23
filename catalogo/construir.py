"""Une los CSV de Wikidata en catalogo.parquet, una fila por cuadro."""
import pandas as pd,pathlib,urllib.parse,re
R=pathlib.Path(__file__).parent.parent/"datos/raw"; rd=lambda n:pd.read_csv(R/f"wd_{n}.csv",dtype=str,keep_default_na=False)
q=lambda s:s.str.rsplit("/",n=1).str[-1]
b=rd("base"); b["p"]=q(b.p); b["file"]=b.img.str.split("Special:FilePath/").str[-1].map(urllib.parse.unquote); b["y"]=pd.to_numeric(b.d.str[:4],errors="coerce")
g=b.groupby("p").agg(file=("file","first"),y0=("y","min"),y1=("y","max"))
def lst(n,c="l"): d=rd(n); d["p"]=q(d.p); return d.groupby("p")[c].agg(lambda s:"|".join(dict.fromkeys(s)))
l=rd("label"); l["p"]=q(l.p); g["title"]=l.drop_duplicates("p").set_index("p").l
l=rd("label_any"); l["p"]=q(l.p); g["title_alt"]=l.set_index("p").x
g["genre"]=lst("genre"); g["depicts"]=lst("depicts"); g["place"]=lst("place"); g["inv"]=lst("inv","i"); g["url"]=lst("url","u")
c=rd("creator"); c["p"]=q(c.p); c["c"]=q(c.c); ci=rd("creator_info"); ci["c"]=q(ci.c); ci["n"]=pd.to_numeric(ci.n,errors="coerce").fillna(0).astype(int); ci=ci.sort_values("n",ascending=False).drop_duplicates("c")
c=c.merge(ci,on="c",how="left"); c["n"]=c.n.fillna(0).astype(int); c=c.sort_values("n",ascending=False).drop_duplicates("p").set_index("p")
g["artist_q"]=c.c; g["artist"]=c.l; g["born"]=c.b.str[:4]; g["died"]=c.e.str[:4]; g["artist_fame"]=c.n
k=rd("coll"); k["p"]=q(k.p); k["k"]=q(k.k); lc=rd("loc_country"); lc["k"]=q(lc.k); k=k.merge(lc.drop_duplicates("k").rename(columns={"l":"country"}),on="k",how="left")
g["museum"]=k.groupby("p").l.agg(lambda s:"|".join(dict.fromkeys(s))); g["country"]=k.dropna(subset="country").groupby("p").country.first()
s=rd("sitelinks"); s["p"]=q(s.p); s["n"]=s.n.astype(int); g["fame"]=s.groupby("p").n.max(); g["fame"]=g.fame.fillna(0).astype(int); g["artist_fame"]=g.artist_fame.fillna(0).astype(int)
for x in g.columns:
    if not pd.api.types.is_numeric_dtype(g[x]): g[x]=g[x].astype(object).where(g[x].notna(),"")
KW=r"\bmoon|moonl|\blune\b|clair de lune|\bmond|mondschein|\bmaan|\bmån|\bmaane|\bluna\b|kuutam|ksi[eę]życ|\bměs[ií]c|\bлун|\bnight|\bnuit|\bnacht|\bnat\b|\bnatt|\bnoche|\bnotte|\bnoite|\bnoc\b|\bночь|nocturn|\bstar(?:s|ry|light)?\b|étoile|\bstern|\bsterren|\bstjern|\bstjärn|estrella|\bstell[ae]\b|gwiazd|\bzvezd|\bcomet|\bplanet|\beclips|\bmeteor|twilight|\bdusk|crépuscule|dämmerung|abend|evening|\bavond|\baften|\bkväll|\bsoir\b|\bsera\b|crescent|sunset|sunrise|sundown|soleil|sonnenunter|sonnenauf|zonsonder|solnedgang|tramonto|puesta de sol|\bdawn|\baube\b|\baurora b|milky way"
txt=(g.title+" "+g.title_alt+" "+g.depicts).str.lower(); g["kw"]=txt.str.contains(KW,regex=True)
g.reset_index().to_parquet(R.parent/"catalogo.parquet")
print(len(g),"cuadros |",g.museum[g.museum!=""].str.split("|").explode().nunique(),"museos/colecciones | pintores",g.artist_q.nunique(),"| palabra clave",g.kw.sum())
land=g.genre.str.contains("landscape|marine|cityscape|veduta|seascape|nocturne|winter|river|architect",case=False); ex=g.genre.str.contains("portrait|still life|nude|animal art|floral|miniature|fan painting|church interior|interior|abstract|botanical",case=False)
for f in (0,3,5,8,12,20,30): m=g.artist_fame>=f; print("pintor ≥",f,"| paisajes",(m&land).sum(),"| clave",(m&g.kw).sum(),"| sin género",(m&(g.genre=="")).sum(),"| no excluidos",(m&~ex).sum())

u=g[(g.artist_fame>=8)|(g.fame>=1)|g.kw]
print("universo propuesto",len(u),"sin excluidos",(~ex.loc[u.index]|u.kw).sum()); print(g[g.kw].sample(12,random_state=2)[["title","title_alt","artist","y0","museum"]].to_string())
print(g.museum.str.split("|").explode().value_counts().head(25))
