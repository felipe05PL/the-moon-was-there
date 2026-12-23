"""Slovak National Gallery landscapes from webumenia.sk, which allows it with a 5-second pause (robots.txt). Saves datos/img/330/<last two>/<QID>.jpg"""
import pandas as pd,requests,pathlib,time,re
S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"
a=pd.read_parquet("datos/ampliacion.parquet"); d=a[a.museum.fillna("").str.contains("Slovak National Gallery")]; n=bad=0
for r in d.itertuples():
    o=pathlib.Path(f"datos/img/330/{r.p[-2:]}/{r.p}.jpg"); m=re.search(r"\b(O|K|DK|P) ?(\d+)",str(r.inv))
    if o.exists() or not m: continue
    try: x=S.get(f"https://www.webumenia.sk/dielo/nahlad/SVK:SNG.{m[1]}_{m[2]}/330",timeout=20)
    except requests.RequestException: time.sleep(20); continue
    if x.ok and x.headers.get("content-type","").startswith("image"): o.parent.mkdir(parents=True,exist_ok=True); o.write_bytes(x.content); n+=1
    else: bad+=1
    if (n+bad)%25==0: print(n,bad,flush=True)
    time.sleep(5)
print("FIN",n,bad)
