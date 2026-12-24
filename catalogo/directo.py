"""Paintings straight from the museum's own page (no Wikimedia). One thread per site, robots.txt obeyed, one request every 2.5 s.
Usage: directo.py probe|run list.tsv   (list.tsv = QID<TAB>page url)"""
import sys,re,io,time,html,pathlib,collections,urllib.parse as U,urllib.robotparser as RP,concurrent.futures as cf,requests
from PIL import Image
UA="paintings-sky-research/0.1 (non-commercial research script)"; mode,path=sys.argv[1:3]
PAT=[r'(https://www\.parismuseescollections\.paris\.fr/sites/default/files/styles/pm_notice/[^"\'\s]+)',r'href=["\'](/media/[^"\']+_repro\.jpg)',r'<meta[^>]+(?:property|name)=["\'](?:og:image(?::secure_url|:url)?|twitter:image(?::src)?)["\'][^>]*content=["\']([^"\']+)',r'<meta[^>]+content=["\']([^"\']+)["\'][^>]*(?:property|name)=["\'](?:og:image|twitter:image)',r'(https?://[^"\'\s]+/iiif/[^"\'\s]+?/full/[^"\'\s]+?\.jpg)',r'(https://ms01\.nasjonalmuseet\.no/iip/[^"\'\s]+?default\.jpg)']
def site(url):
    p=U.urlsplit(url); r=RP.RobotFileParser(); s=requests.Session(); s.headers["User-Agent"]=UA
    try:
        t=s.get(f"{p.scheme}://{p.netloc}/robots.txt",timeout=12); r.parse(t.text.splitlines() if t.ok and "<html" not in t.text[:300].lower() else [])
    except requests.RequestException: r.parse([])
    return s,r
def image(s,r,url,wait):
    if not r.can_fetch(UA,url): return "robots",None
    try: t=s.get(url,timeout=20)
    except requests.RequestException as e: return type(e).__name__,None
    if not t.ok: return t.status_code,None
    c=[]
    for q in PAT: c+=[html.unescape(x) for x in re.findall(q,t.text,re.I)]
    c=[U.urljoin(t.url,x) for x in dict.fromkeys(c) if not re.search(r"logo|favicon|placeholder|default[-_]?(share|image)|social",x,re.I)]
    if not c: return "no image",None
    u=re.sub(r"/full/[^/]*,[^/]*/0/","/full/800,/0/",c[0]) if "ms01.nasjonal" in c[0] else c[0]
    time.sleep(wait)
    try:
        if U.urlsplit(u).netloc==U.urlsplit(url).netloc and not r.can_fetch(UA,u): return "robots img",None
        g=s.get(u,timeout=30); im=Image.open(io.BytesIO(g.content)).convert("RGB")
    except Exception as e: return "img "+type(e).__name__,None
    if min(im.size)<180: return f"small {im.size}",None
    return u,im
def dom(rows):
    out=collections.Counter(); s,r=site(rows[0][1]); d=U.urlsplit(rows[0][1]).netloc; w=max(2.5,float(r.crawl_delay(UA) or 0)); seen={}; bad=0
    if w>30: return d,f"crawl-delay {w}"
    for q,u in rows[:2] if mode=="probe" else rows:
        o=pathlib.Path(f"datos/img/330/{q[-2:]}/{q}.jpg")
        if o.exists(): continue
        k,im=image(s,r,u,1 if mode=="probe" else w/2); ok=im is not None; bad=0 if ok else bad+1
        if ok:
            h=hash(im.resize((24,24)).tobytes())
            if h in seen: out["repeated"]+=1; ok=False; seen[h].unlink(missing_ok=True); bad+=1  # the site's banner, not the painting
            elif mode=="run": im.thumbnail((900,900)); o.parent.mkdir(parents=True,exist_ok=True); im.save(o,quality=88); seen[h]=o
            else: seen[h]=pathlib.Path("/nonexistent")
        out["ok" if ok else str(k)[:40]]+=1
        if mode=="probe": out[f"{k} {im.size if im else ''}"[:110]]+=0
        if bad>=8 or k in(403,429): out["STOP"]+=1; break
        if mode=="run" and sum(out.values())%50==0: print(time.strftime("%H:%M"),d,dict(out),flush=True)
        time.sleep(1 if mode=="probe" else w/2)
    return d,dict(out)
G=collections.defaultdict(list)
for l in open(path):
    q,u=l.rstrip("\n").split("\t"); G[U.urlsplit(u).netloc].append((q,u))
with cf.ThreadPoolExecutor(40) as x:
    for f in cf.as_completed([x.submit(dom,v) for v in G.values()]):
        try: print(*f.result(),flush=True)
        except Exception as e: print("ERR",type(e).__name__,str(e)[:80],flush=True)
print("FIN",flush=True)
