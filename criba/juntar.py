import json,glob,pandas as pd,collections
T={}
for f in glob.glob("datos/hojas/*/*.tsv"):
    for l in open(f):
        p=l.rstrip("\n").split("\t"); T[p[1]]=p[2:]
R=[];n=0;bad=0
for f in glob.glob("criba/etiquetas/*.jsonl"):
    for l in open(f):
        l=l.strip()
        if not l: continue
        try: o=json.loads(l)
        except Exception: bad+=1; continue
        if "sheet" in o: n+=o.get("checked",0); continue
        if o.get("id") in T: o["title"],o["artist"],o["date"]=T[o["id"]][:3]; R.append(o)
        else: bad+=1
d=pd.DataFrame(R).drop_duplicates("id"); d.to_parquet("datos/etiquetas.parquet"); print("vistos",n,"con astro",len(d),"malas",bad)
