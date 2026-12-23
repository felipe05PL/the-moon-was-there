"""Decide qué cuadros se miran y en qué orden."""
import pandas as pd
g=pd.read_parquet("datos/catalogo.parquet")
died=pd.to_numeric(g.died,errors="coerce"); born=pd.to_numeric(g.born,errors="coerce")
pd_ok=(died<=1955)|(died.isna()&(g.y0<=1900))|(born<=1860)          # vida + 70 años
ex=g.genre.str.contains("portrait|still life|nude|animal art|floral|miniature|fan painting|church interior|interior|abstract|botanical|flower|bodeg",case=False)
land=g.genre.str.contains("landscape|marine|cityscape|veduta|seascape|nocturne|winter|river|architect",case=False)
known=(g.artist_fame>=8)|(g.fame>=1)
u=g[pd_ok&((known&~ex)|(g.kw&((g.artist_fame>=3)|(g.fame>=1)|(g.museum!=""))))].copy()
u["prio"]=3; u.loc[(g.genre=="")|(g.fame>=1),"prio"]=2; u.loc[land,"prio"]=1; u.loc[u.kw,"prio"]=0
u=u.sort_values(["prio","artist_fame"],ascending=[True,False]).drop_duplicates("file")
u.to_parquet("datos/universo.parquet"); print(len(u)); print(u.prio.value_counts().sort_index()); print("sin derechos libres claros:",(~pd_ok).sum())
