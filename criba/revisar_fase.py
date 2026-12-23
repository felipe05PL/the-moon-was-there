"""Random sample of one phase label, to check the labels by eye: revisar_fase.py <seed> <phase> <N> <out.jpg>"""
import sys,pandas as pd; sys.path.insert(0,"criba"); from hoja import hoja
seed,ph,N,out=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),sys.argv[4]
d=pd.read_parquet("datos/etiquetas.parquet"); d=d[d.body.str.contains("moon")&(d.phase==ph)]; s=d.sample(min(N,len(d)),random_state=seed); src={}
def img(k):
    if k[:2]!="wa": return f"datos/img/m/{k}.jpg"
    f,i=k[2:].split("_")
    if f not in src: src[f]=pd.read_parquet(f"datos/wikiart/{f}.parquet",columns=["image"]).image
    return src[f].iloc[int(i)]["bytes"]
hoja([(f"{r.id} {r.title[:22]}",img(r.id)) for r in s.itertuples()],out,6,300); print(len(d),list(s.id))
