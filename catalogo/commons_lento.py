"""Commons a ~8 imágenes/min. Lista = líneas 'QID<TAB>archivo'. Uso: commons_lento.py lista.tsv ancho"""
import sys,time,hashlib,urllib.parse,requests,pathlib
W=sys.argv[2]; S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"
def url(f):
    f=f.replace(" ","_"); f=f[0].upper()+f[1:]; h=hashlib.md5(f.encode()).hexdigest(); e=urllib.parse.quote(f,safe=""); x=f.lower().rsplit(".",1)[-1]
    return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{e}/"+(f"lossy-page1-{W}px-{e}.jpg" if x.startswith("tif") else f"{W}px-{e}")
n=0; wait=7.2
for l in open(sys.argv[1]):
    q,f=l.rstrip("\n").split("\t"); o=pathlib.Path(f"datos/img/{W}/{q[-2:]}/{q}.jpg")
    if o.exists(): continue
    for i in range(6):
        t=time.time()
        try: r=S.get(url(f),timeout=60)
        except requests.RequestException: time.sleep(20); continue
        if r.status_code==200 and r.headers.get("content-type","").startswith("image"): o.parent.mkdir(parents=True,exist_ok=True); o.write_bytes(r.content); n+=1
        elif r.status_code==429: time.sleep(max(15,int(r.headers.get("Retry-After") or 15))); continue
        elif r.status_code in(400,404) and i==0:
            time.sleep(wait); r=S.get("https://commons.wikimedia.org/wiki/Special:FilePath/"+urllib.parse.quote(f,safe=""),params={"width":W},timeout=60)
            if r.ok and r.headers.get("content-type","").startswith("image"): o.parent.mkdir(parents=True,exist_ok=True); o.write_bytes(r.content); n+=1
            else: print("fallo",q,r.status_code,flush=True)
        else: print("fallo",q,r.status_code,flush=True)
        if n%50==0: print(time.strftime("%H:%M"),n,flush=True)
        time.sleep(max(0,wait-(time.time()-t))); break
print("FIN",n)
