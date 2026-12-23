import json,glob,sys,random,io,pandas as pd
sys.path.insert(0,"criba"); from hoja import hoja
random.seed(int(sys.argv[1])); N=int(sys.argv[2]); out=sys.argv[3]; pre=sys.argv[4]
none=[]
for f in glob.glob(f"criba/etiquetas/{pre}*.jsonl"):
    for l in open(f):
        o=json.loads(l) if l.strip() else {}
        if "sheet" in o:
            T=[r.rstrip("\n").split("\t") for r in open(f"datos/hojas/{pre}/{str(o['sheet'])[-3:].zfill(3)}.tsv")]
            none+=[T[i-1] for i in o["none"] if 0<i<=len(T)]
S=random.sample(none,N); src={}
def img(k):
    if k[:2]!="wa": return f"datos/img/m/{k}.jpg"
    f,i=k[2:].split("_"); src.setdefault(f,None)
    if src[f] is None: src[f]=pd.read_parquet(f"datos/wikiart/{f}.parquet",columns=["image"]).image
    return src[f].iloc[int(i)]["bytes"]
hoja([(f"{r[0]} {r[2][:26]}",img(r[1])) for r in S],out,8,190); print(len(none),"descartes;",[r[1] for r in S])
