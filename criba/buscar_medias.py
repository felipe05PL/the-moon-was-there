"""Bias check: does the preselection miss half Moons? Ask the image model for half Moons directly and show the best ones we never looked at."""
import sys,numpy as np,pandas as pd,torch; sys.path.insert(0,"criba"); from clip import model,dev; from hoja import hoja
Q=["a painting with a half moon in the sky","the first quarter moon, half lit, in the evening sky of a painting","a landscape painting with a half moon above","a drawing of the half moon","the last quarter moon in a painted sky"]
m,pr=model(); x=pr.tokenizer(Q,padding="max_length",max_length=64,truncation=True,return_tensors="pt").to(dev)
with torch.no_grad(): o=m.get_text_features(input_ids=x["input_ids"]); o=getattr(o,"pooler_output",o)
T=torch.nn.functional.normalize(o.float(),dim=-1).cpu().numpy(); no=np.load("datos/emb/textos.npz")["no"]; R=[]
for tag in ("wikiart","museos","commons"):
    z=np.load(f"datos/emb/{tag}.npz"); E=z["e"].astype("f4"); R.append(pd.DataFrame({"id":z["ids"],"s":(E@T.T).max(1)-(E@no.T).max(1)}))
d=pd.concat(R).drop_duplicates("id").sort_values("s",ascending=False).reset_index(drop=True); d["rank"]=d.index
import glob; seen=set()
for f in glob.glob("datos/hojas/*/*.tsv"): seen|={l.split("\t")[1] for l in open(f) if "\t" in l}
e=pd.read_parquet("datos/etiquetas.parquet"); print("rango de las 3 medias conocidas:",{r.id:int(d[d.id==r.id]["rank"].iloc[0]) for r in e[e.phase=="half"].itertuples() if (d.id==r.id).any()}); print("ya vistas entre las 500 primeras:",d.id[:500].isin(seen).sum(),"entre las 2000:",d.id[:2000].isin(seen).sum())
n=d[~d.id.isin(seen)].head(96); src={}
def img(k):
    if k[0]=="Q": return glob.glob(f"datos/img/500/*/{k}.jpg")[0]
    if k[:2]!="wa": return f"datos/img/m/{k}.jpg"
    f,i=k[2:].split("_")
    if f not in src: src[f]=pd.read_parquet(f"datos/wikiart/{f}.parquet",columns=["image"]).image
    return src[f].iloc[int(i)]["bytes"]
hoja([(r.id,img(r.id)) for r in n.itertuples()],sys.argv[1],12,150)
