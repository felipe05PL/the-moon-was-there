"""Gets a better picture (1280 px) for the works of a batch file: museums from their own server, the rest from Commons. Usage: mejor_imagen.py batches.json"""
import sys,json,re,time,hashlib,urllib.parse,unicodedata,pathlib,requests,glob,io,pandas as pd
from PIL import Image
S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"
R=pathlib.Path("."); ids=[i for v in json.load(open(sys.argv[1])).values() for i in v]; out=lambda i:R/f"datos/img/1280/{i[-2:]}/{i}.jpg"
N=lambda t:set(re.sub(r"[^a-z0-9]+"," ",unicodedata.normalize("NFKD",str(t or "")).encode("ascii","ignore").decode().lower()).split())-set("the a an of at in on by and de la le jpg".split())
e=pd.read_parquet("datos/etiquetas.parquet").set_index("id"); m=pd.read_parquet("datos/wikiart_meta.parquet",columns=["id","qid","match"]).set_index("id")
c=pd.concat([pd.read_parquet(f"datos/{f}.parquet")[["p","file"]] for f in ("ampliacion","universo","catalogo")]).drop_duplicates("p").set_index("p").file
J={r["id"]:r for f in glob.glob("datos/museos/*.json") for r in json.load(open(f))}; info=json.load(open("datos/mejor_imagen.json")) if pathlib.Path("datos/mejor_imagen.json").exists() else {}
def save(i,b): o=out(i); o.parent.mkdir(parents=True,exist_ok=True); im=Image.open(io.BytesIO(b)).convert("RGB"); im.thumbnail((1600,1600)); im.save(o,quality=90)
def get(u,**k):
    for n in range(6):
        t=time.time(); r=S.get(u,timeout=60,**k); time.sleep(max(0,6.5-(time.time()-t)))
        if r.status_code!=429: return r
        time.sleep(max(15,int(r.headers.get("Retry-After") or 15)))
    return r
def commons(i,f):
    r=get("https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(f,safe=""),params={"width":1280})
    if r.ok and r.headers.get("content-type","").startswith("image"): save(i,r.content); info[i]={"commons_file":f}; return True
for i in ids:
    if out(i).exists(): continue
    try:
        if i in J:
            r=S.get(J[i].get("img_full") or J[i]["img"],timeout=60); 
            if r.ok: save(i,r.content); info[i]={"museum_url":J[i].get("url","")}; print("museo",i,flush=True); continue
        q=i if i[0]=="Q" else (m.qid.get(i) if i in m.index and (m.match.get(i) or 0)>=1 else None)
        if q and q in c.index and commons(i,c[q]): info[i]["qid"]=q; print("ficha",i,flush=True); continue
        t,a=e.title[i],e.artist[i]; a=re.sub(r"\s*\(.*","",a)
        for n in range(2):
            j=get("https://commons.wikimedia.org/w/api.php",params=dict(action="query",list="search",srsearch=f"{a.split()[-1]} {re.sub(r'[^\\w ]+',' ',t)}",srnamespace=6,srlimit=8,format="json")).json()
            if "query" in j: break
            print("api",str(j)[:140],flush=True); time.sleep(8)
        r=j["query"]["search"]
        k=N(t); best=max(((len(k&N(x["title"]))/max(1,len(k)),x["title"][5:]) for x in r if N(a.split()[-1])<=N(x["title"])),default=(0,""))
        if best[0]>=.6 and commons(i,best[1]): print("buscada",i,t,"->",best[1],flush=True)
        else: print("SIN",i,t,[x["title"][5:60] for x in r[:3]],flush=True)
    except Exception as x: print("error",i,repr(x)[:120],flush=True)
    json.dump(info,open("datos/mejor_imagen.json","w"),ensure_ascii=False,indent=0)
json.dump(info,open("datos/mejor_imagen.json","w"),ensure_ascii=False,indent=0); print("FIN",flush=True)
