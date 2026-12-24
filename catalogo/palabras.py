"""Night words asked to the museums' own open catalogues (nothing from Wikimedia). Usage: palabras.py vam|princeton|getty|staedel|wellcome|rijksp
Writes datos/museos/pal_<name>.json and ~800 px pictures in datos/img/pal/. One request at a time per museum."""
import sys,re,io,json,time,pathlib,html,requests
from PIL import Image
n=sys.argv[1]; S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"; W={}; T0=time.time()
EN="moonlight,moonlit,moonrise,moon,nocturne,night,sunset,sunrise,twilight,evening,dusk,dawn,comet,eclipse,stars,aurora,meteor".split(","); BAD=re.compile(r"knight|night ?(gown|dress|cap|watch|light|shirt|table)|midsummer night|christmas|portrait|madonna|virgin|photo|poster|textile|silk|ring|ceramic|fan\b|costume|theatre|playbill|manuscript|leaf from|initial",re.I)
def J(u,**k):
    for i in range(4):
        try:
            r=S.get(u,timeout=40,**k)
            if r.status_code==200: return r
            if r.status_code in(403,404,410): return None
        except requests.RequestException: pass
        time.sleep(4*(i+1))
def years(t): return [int(x) for x in re.findall(r"\b1[4-9]\d\d\b",str(t))]
def add(i,museum,title,artist,date,img,page,medium="",desc="",lic=""):
    y=years(date)
    if not img or BAD.search(f"{title} {medium}") or (y and min(y)>1945): return
    W[i]=dict(id=i,museum=museum,title=re.sub(r"\s+"," ",str(title)),artist=artist or "",y0=min(y) if y else None,y1=max(y) if y else None,date=str(date),medium=medium or "",img=img,page=page,desc=re.sub("<[^>]+>"," ",str(desc or ""))[:600],lic=lic)
def vam():
    for w in EN:
        for p in range(1,4):
            r=J("https://api.vam.ac.uk/v2/objects/search",params=dict(q_object_title=w,images_exist=1,page_size=100,page=p,made_before_year=1945)); time.sleep(1.2)
            R=r.json()["records"] if r else []
            for x in R:
                if re.search(r"paint|watercolo|drawing|oil|sketch|gouache|pastel|print|etching|lithograph|aquatint|engraving|mezzotint",x["objectType"],re.I): add("vam"+x["systemNumber"],"Victoria and Albert Museum",x["_primaryTitle"],(x.get("_primaryMaker") or {}).get("name"),x["_primaryDate"],(x.get("_images") or {}).get("_iiif_image_base_url","")+"full/!800,800/0/default.jpg","https://collections.vam.ac.uk/item/"+x["systemNumber"],x["objectType"],lic="V&A terms")
            if len(R)<100: break
def princeton():
    for w in EN:
        r=J("https://data.artmuseum.princeton.edu/search",params=dict(q=w,type="artobjects",size=150)); time.sleep(1.5)
        for h in (r.json()["hits"]["hits"] if r else []):
            x=h["_source"]; im=(x.get("primaryimage") or [None])[0]
            if im and re.search(r"moon|night|noctur|sun|twilight|evening|dusk|dawn|comet|eclips|star|auror",str(x.get("displaytitle")),re.I): add(f"prin{x['objectid']}","Princeton University Art Museum",x["displaytitle"],(x.get("displaymaker") or "").split(",")[0],x.get("displaydate"),im+"/full/!800,800/0/default.jpg",f"https://artmuseum.princeton.edu/collections/objects/{x['objectid']}",x.get("medium"))
def getty():
    q='PREFIX crm: <http://www.cidoc-crm.org/cidoc-crm/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> SELECT DISTINCT ?o ?l WHERE { ?o a crm:E22_Human-Made_Object ; rdfs:label ?l . FILTER(REGEX(?l,"moonlight|moonlit|moonrise|by moon|nocturn|sunset|sunrise|twilight|dusk|dawn|comet|eclipse| moon| evening| night","i")) } LIMIT 1500'
    r=J("https://data.getty.edu/museum/collection/sparql",params=dict(query=q),headers={"Accept":"application/sparql-results+json"})
    for b in r.json()["results"]["bindings"]:
        l=b["l"]["value"]
        if BAD.search(l) or re.search(r"\(\d\d\.X[AMPBCDE]\.|\(Ms\.",l): continue
        x=J(b["o"]["value"],headers={"Accept":"application/ld+json"}); time.sleep(.5)
        if not x: continue
        x=x.json(); d=json.dumps(x); im=re.findall(r'https://media\.getty\.edu/iiif/image/[0-9a-f-]+',d); pb=x.get("produced_by") or {}; dt=" ".join(str(i.get("content","")) for i in (pb.get("timespan") or {}).get("identified_by",[]))
        ty=" ".join(str(c.get("_label","")) for c in x.get("classified_as",[]))
        if "hotograph" in ty: continue
        add("getty"+x["id"].split("/")[-1][:12],"J. Paul Getty Museum",l,"; ".join(sorted({a.get("_label","") for p in (pb.get("part") or [pb]) for a in p.get("carried_out_by",[])})),dt,(im[0]+"/full/!800,800/0/default.jpg") if im else "",x["id"],ty)
def staedel():
    for w in "moon,moonlight,night,sunset,evening,twilight,dawn,comet,stars,sunrise,dusk".split(","):
        r=J("https://sammlung.staedelmuseum.de/en/search",params=dict(q=w)); time.sleep(2.5)
        for u in dict.fromkeys(re.findall(r'/en/work/[a-z0-9-]+',r.text if r else "")):
            if "staed"+u[9:] in W: continue
            h=J("https://sammlung.staedelmuseum.de"+u); time.sleep(2)
            if not h: continue
            m=lambda k:html.unescape((re.findall(rf'<meta[^>]+(?:property|name)="{k}"[^>]+content="([^"]*)',h.text) or [""])[0]); t=re.sub(r"<[^>]+>"," ",h.text)
            add("staed"+u[9:],"Städel Museum",m("og:title"),"",(re.findall(r"(?:Dat|dat)[a-z]*[^0-9]{0,40}(1[4-9]\d\d[^<\n]{0,20})",t) or [""])[0],m("og:image"),"https://sammlung.staedelmuseum.de"+u,"",m("og:description"))
def wellcome():
    for w in ("comet","eclipse of the sun","lunar eclipse","meteor","aurora borealis","moonlight","night sky"):
        r=J("https://api.wellcomecollection.org/catalogue/v2/works",params={"query":w,"workType":"k,q","items.locations.locationType":"iiif-image","pageSize":100,"include":"production,contributors,items"}); time.sleep(1.5)
        for x in (r.json()["results"] if r else []):
            i=(x.get("thumbnail") or {}).get("url",""); g=re.search(r"/image/([^/]+)/",i) or re.search(r"thumbs/([^/]+)/",i)
            if g: add("well"+x["id"],"Wellcome Collection",x["title"],"; ".join(c["agent"]["label"] for c in x.get("contributors",[])),x["production"][0]["label"] if x.get("production") else "",f"https://iiif.wellcomecollection.org/image/{g[1]}/full/!800,800/0/default.jpg","https://wellcomecollection.org/works/"+x["id"],(x.get("physicalDescription") or ""),x.get("description"),((x.get("thumbnail") or {}).get("license") or {}).get("id",""))
def rijksp():
    A={"Accept":"application/ld+json"}; ids=[]
    for w in ("maanlicht","maneschijn","volle maan","nachtgezicht","nachtstuk","zonsondergang","zonsopgang","komeet","zonsverduistering","maansverduistering","schemering","avondstemming","sterrenhemel","noorderlicht"):
        for ty in ("drawing","print"):
            r=J("https://data.rijksmuseum.nl/search/collection",params=dict(title=w,type=ty,imageAvailable="true")); ids+=[x["id"].split("/")[-1] for x in (r.json().get("orderedItems",[]) if r else [])]; time.sleep(.6)
    ids=list(dict.fromkeys(ids)); print("rijks",len(ids),flush=True); R=lambda i:J(f"https://data.rijksmuseum.nl/{i.split('/')[-1]}",headers=A)
    for i in ids[:900]:
        try:
            o=R(i).json(); v=R(o["shows"][0]["id"]).json(); d=R(v["digitally_shown_by"][0]["id"]).json(); im=d["access_point"][0]["id"]; nm=[c["content"] for c in o.get("identified_by",[]) if c.get("type")=="Name"]; pr=o.get("produced_by") or {}
            who="; ".join(c["content"] for p in (pr.get("part") or [pr]) for c in p.get("referred_to_by",[]) if isinstance(c.get("content"),str))[:80]; inv=next((c["content"] for c in o["identified_by"] if c.get("type")=="Identifier"),"")
            add("rp"+i,"Rijksmuseum",nm[-1] if nm else "",who,json.dumps(pr.get("timespan",{})),re.sub(r"/full/.*","/full/!800,800/0/default.jpg",im),"https://www.rijksmuseum.nl/en/collection/"+inv); time.sleep(.3)
        except Exception: pass
        if len(W)%50==0: print(time.strftime("%H:%M"),len(W),flush=True)
f=pathlib.Path(f"datos/museos/pal_{n}.json")
if f.exists(): W=json.loads(f.read_text())
else: globals()[n](); f.write_text(json.dumps(W,ensure_ascii=False))
print(n,"fichas",len(W),flush=True); D=pathlib.Path("datos/img/pal"); D.mkdir(exist_ok=True); c=[0,0]
for r in W.values():
    o=D/f"{r['id']}.jpg"
    if o.exists(): continue
    x=J(r["img"])
    try: im=Image.open(io.BytesIO(x.content)).convert("RGB"); im.thumbnail((900,900)); im.save(o,quality=88); c[0]+=1
    except Exception: c[1]+=1
    time.sleep(.8)
print("FIN",n,c,round(time.time()-T0),flush=True)
