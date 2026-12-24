"""Smithsonian Open Access (CC0 bulk metadata, no key): drawings, prints and paintings whose title or notes name the Moon, the night, a sunset… or carry a written day.
smithsonian.py <unit>  → datos/museos/pal_si_<unit>.json + pictures in datos/img/pal/"""
import sys,re,json,pathlib,requests,io,time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
U=sys.argv[1]; B=f"https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/{U}/"; H={"User-Agent":"paintings-sky-research/0.1 (non-commercial research script)"}
D=pathlib.Path("datos/raw/si")/U; D.mkdir(parents=True,exist_ok=True); S=requests.Session(); S.headers.update(H)
L=S.get(B+"index.txt",timeout=30).text.split()
def g(u):
    o=D/u.split("/")[-1]
    if not o.exists():
        for _ in range(3):
            try: r=S.get(u,timeout=60); r.raise_for_status(); o.write_bytes(r.content); break
            except Exception: time.sleep(3)
with ThreadPoolExecutor(6) as p: list(p.map(g,L))
W=re.compile(r"\b(moon\w*|night\w*|nocturn\w*|sunset\w*|sunrise\w*|twilight|dusk|dawn|evening|afterglow|aurora\w*|comet\w*|eclipse\w*|meteor\w*|stars?|starry|venus|jupiter)\b",re.I)
M="january|february|march|april|may|june|july|august|september|october|november|december|jan|feb|mar|apr|jun|jul|aug|sept?|oct|nov|dec"
F=re.compile(rf"\b(?:{M})\.? \d{{1,2}}(?:st|nd|rd|th)?,? 1[5-9]\d\d\b|\b\d{{1,2}}(?:st|nd|rd|th)? (?:{M})\.?,? 1[5-9]\d\d\b",re.I)
T=re.compile(r"drawing|print|painting|sketch|watercolor|oil",re.I); R={}
for f in sorted(D.glob("*.txt")):
    for l in open(f):
        if not (W.search(l) or F.search(l)): continue
        o=json.loads(l); c=o["content"]; ft=c.get("freetext",{}); d=c.get("descriptiveNonRepeating") or {}
        if not d.get("record_ID"): continue
        ty=" ".join(x["content"] for x in ft.get("objectType",[])+ft.get("physicalDescription",[]))
        if not T.search(ty): continue
        me=[m for m in d.get("online_media",{}).get("media",[]) if m.get("type")=="Images"]
        if not me: continue
        t=o.get("title",""); no=" ".join(x["content"] for x in ft.get("notes",[])); a="; ".join(x["content"] for x in ft.get("name",[])); y=" ".join(x["content"] for x in ft.get("date",[]))
        w=bool(W.search(t)); k=F.search(t+" "+no+" "+y)
        if not w and not k: continue
        R[d["record_ID"]]=dict(id="si"+re.sub(r"\W","",d["record_ID"]),title=t,artist=re.sub(r",? ?(American|British|French|German|Italian)?,? ?(b\. .*)?$","",a.split(";")[0]),names=a,date=y,day=k.group(0) if k else None,notes=no[:900],place="; ".join(x["content"] for x in ft.get("place",[])),url=d.get("record_link") or d.get("guid"),img=me[0]["content"],rights=me[0].get("usage",{}).get("access"),type=ty[:120])
json.dump(R,open(f"datos/museos/pal_si_{U}.json","w"),ensure_ascii=False,indent=0); print("fichas",len(R),"con día",sum(bool(r["day"]) for r in R.values()),flush=True)
def im(r):
    o=pathlib.Path(f"datos/img/pal/{r['id']}.jpg")
    if o.exists(): return
    try: x=S.get(r["img"]+("&max=900" if "?" in r["img"] else "?max=900"),timeout=60); i=Image.open(io.BytesIO(x.content)).convert("RGB"); i.thumbnail((900,900)); i.save(o,quality=88)
    except Exception as e: print("fallo",r["id"],type(e).__name__,flush=True)
    time.sleep(1)
if "--img" in sys.argv:
    with ThreadPoolExecutor(3) as p: list(p.map(im,[r for r in R.values() if "--palabra" not in sys.argv or W.search(r["title"])]))
    print("FIN",flush=True)
