"""Fichas e imágenes (~500 px) de museos con API o datos abiertos. Uso: museos.py met|nga|cma|aic|saam"""
import sys,csv,io,json,re,time,pathlib,requests,concurrent.futures as cf,pandas as pd
H={"User-Agent":"paintings-sky-research/0.1 (non-commercial research script)"}; S=requests.Session(); S.headers.update(H); S.headers["AIC-User-Agent"]="paintings-sky-research"
KW=re.compile(r"moon|night|nocturn|\bstar(s|ry|light)?\b|twilight|dusk|evening|sunset|sunrise|dawn|comet|eclipse|planet|venus|meteor|aurora|crescent|lune|nuit|mond|nacht|abend",re.I)
name=sys.argv[1]; OUT=pathlib.Path("datos/museos")
def get(u,**k):
    for i in range(5):
        try:
            r=S.get(u,timeout=60,**k)
            if r.status_code==200: return r
            if r.status_code in(404,410): return None
        except requests.RequestException: pass
        time.sleep(1.5*(i+1))
def met():
    f=OUT/"MetObjects.csv"
    if not f.exists(): f.write_bytes(get("https://media.githubusercontent.com/media/metmuseum/openaccess/master/MetObjects.csv").content)
    d=pd.read_csv(f,dtype=str,keep_default_na=False,encoding="utf-8-sig"); e=pd.to_numeric(d["Object End Date"],errors="coerce"); b=pd.to_numeric(d["Object Begin Date"],errors="coerce")
    pd_=d["Is Public Domain"].str.lower()=="true"; paint=d["Classification"].str.contains("Paintings")|d["Object Name"].str.contains("Painting",case=False)
    draw=d["Classification"].str.contains("Drawings|Prints",regex=True)&d["Title"].str.contains(KW.pattern,case=False,regex=True)
    d=d[pd_&(e>=1500)&(b<=1945)&(paint|draw)&~d["Department"].isin(["Asian Art","Egyptian Art","Islamic Art","Greek and Roman Art"])]; print("met candidatos",len(d),flush=True)
    def one(r):
        j=get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{r['Object ID']}"); j=j.json() if j else {}
        if not j.get("primaryImageSmall"): return None
        return dict(id="met"+r["Object ID"],museum="The Metropolitan Museum of Art",title=j["title"],artist=j["artistDisplayName"],y0=j["objectBeginDate"],y1=j["objectEndDate"],date=j["objectDate"],medium=j["medium"],img=j["primaryImageSmall"],img_full=j["primaryImage"],page=j["objectURL"],wd=(j.get("objectWikidata_URL") or "").split("/")[-1],lic="CC0",desc=" ".join(t["term"] for t in (j.get("tags") or [])),inv=j["accessionNumber"])
    with cf.ThreadPoolExecutor(4) as x: return [r for r in x.map(one,d.to_dict("records")) if r]
def nga():
    B="https://raw.githubusercontent.com/NationalGalleryOfArt/opendata/main/data/"; rd=lambda n:pd.read_csv(io.BytesIO(get(B+n).content),dtype=str,keep_default_na=False)
    o,im=rd("objects.csv"),rd("published_images.csv"); im=im[(im.viewtype=="primary")&(im.openaccess=="1")].drop_duplicates("depictstmsobjectid")
    d=o.merge(im,left_on="objectid",right_on="depictstmsobjectid"); y0,y1=pd.to_numeric(d.beginyear,errors="coerce"),pd.to_numeric(d.endyear,errors="coerce")
    d=d[(y1>=1500)&(y0<=1945)&((d.classification=="Painting")|(d.classification.isin(["Drawing","Print"])&(d.title.str.contains(KW.pattern,case=False)|d.assistivetext.str.contains(r"\bmoon\b|starry|crescent moon",case=False))))]
    return [dict(id="nga"+r.objectid,museum="National Gallery of Art, Washington",title=r.title,artist=r.attribution,y0=r.beginyear,y1=r.endyear,date=r.displaydate,medium=r.medium,img=f"{r.iiifurl}/full/!500,500/0/default.jpg",img_full=f"{r.iiifurl}/full/!1600,1600/0/default.jpg",page=f"https://www.nga.gov/artworks/{r.objectid}",wd=r.get("wikidataid",""),lic="CC0",desc=r.assistivetext,inv=r.accessionnum) for r in (x for _,x in d.iterrows())]
def cma():
    L=[]
    for t,q in (("Painting",""),("Drawing","moon"),("Drawing","night"),("Drawing","sunset"),("Print","moonlight")):
        sk=0
        while True:
            j=get("https://openaccess-api.clevelandart.org/api/artworks/",params=dict(type=t,q=q,cc0=1,has_image=1,created_after=1500,created_before=1945,limit=500,skip=sk)).json()["data"]
            for r in j:
                w=(r.get("images") or {}).get("web")
                if w: L.append(dict(id=f"cma{r['id']}",museum="Cleveland Museum of Art",title=r["title"],artist="; ".join(c["description"] for c in r["creators"]),y0=r["creation_date_earliest"],y1=r["creation_date_latest"],date=r["creation_date"],medium=r.get("technique"),img=w["url"],img_full=(r["images"].get("print") or w)["url"],page=r["url"],wd="",lic="CC0",desc=(r.get("description") or "")+" "+(r.get("did_you_know") or ""),inv=r["accession_number"]))
            sk+=500
            if len(j)<500: break
    return list({r["id"]:r for r in L}.values())
def aic():
    L=[]; F="id,title,image_id,artist_title,date_start,date_end,date_display,medium_display,main_reference_number,thumbnail,artwork_type_title,description"
    def run(must,n):
        for p in range(1,n+1):
            r=S.post("https://api.artic.edu/api/v1/artworks/search",json=dict(query=dict(bool=dict(must=must)),limit=100,page=p,fields=F.split(",")),timeout=60).json().get("data",[]); time.sleep(1)
            for x in r:
                if x.get("image_id"): L.append(dict(id=f"aic{x['id']}",museum="Art Institute of Chicago",title=x["title"],artist=x["artist_title"],y0=x["date_start"],y1=x["date_end"],date=x["date_display"],medium=x["medium_display"],img=f"https://www.artic.edu/iiif/2/{x['image_id']}/full/843,/0/default.jpg",img_full=f"https://www.artic.edu/iiif/2/{x['image_id']}/full/843,/0/default.jpg",page=f"https://www.artic.edu/artworks/{x['id']}",wd="",lic="CC0",desc=((x.get("thumbnail") or {}).get("alt_text") or ""),inv=x["main_reference_number"]))
            if len(r)<100: break
    pdm={"term":{"is_public_domain":True}}; dt=[{"range":{"date_end":{"gte":1500}}},{"range":{"date_start":{"lte":1945}}}]
    run([pdm,{"term":{"artwork_type_title.keyword":"Painting"}}]+dt,30)
    for w in ("moonlight","moon","night","nocturne","sunset"): run([pdm,{"match":{"title":w}}]+dt,3)
    return list({r["id"]:r for r in L}.values())
def saam():
    B="https://smithsonian-open-access.s3-us-west-2.amazonaws.com/metadata/edan/saam/"; L=[]
    def one(k):
        o=[]; r=get(f"{B}{k:02x}.txt")
        if not r: return o
        for line in r.text.splitlines():
            try: j=json.loads(line)
            except Exception: continue
            dn=j["content"].get("descriptiveNonRepeating",{}); ft=j["content"].get("freetext",{}); ix=j["content"].get("indexedStructured",{})
            med=[m for m in (dn.get("online_media") or {}).get("media",[]) if m.get("type")=="Images" and (m.get("usage") or {}).get("access")=="CC0"]
            if not med: continue
            ty=" ".join(map(str,ix.get("object_type",[]))); ph=" ".join(x.get("content","") for x in ft.get("physicalDescription",[])); t=j.get("title","")
            if not("ainting" in ty or KW.search(t)): continue
            da=" ".join(x["content"] for x in ft.get("date",[])); y=[int(v) for v in re.findall(r"\b1[5-9]\d\d\b",da)]
            if not y or min(y)>1945: continue
            i=med[0].get("idsId") or med[0]["content"].split("id=")[-1]
            o.append(dict(id="saam"+re.sub(r"\W","",dn.get("record_ID","")).replace("saam_",""),museum="Smithsonian American Art Museum",title=t,artist="; ".join(x["content"].split(",")[0] for x in ft.get("name",[])[:1]),y0=min(y),y1=max(y),date=da,medium=ph[:200],img=f"https://ids.si.edu/ids/deliveryService?id={i}&max=500",img_full=f"https://ids.si.edu/ids/deliveryService?id={i}&max=1600",page=dn.get("record_link",""),wd="",lic="CC0",desc=" ".join(ix.get("topic",[]))[:400],inv=""))
        return o
    with cf.ThreadPoolExecutor(8) as x:
        for r in x.map(one,range(256)): L+=r
    return L
def mia():
    L=[]
    for a,b in ((0,3000),(3000,6000),(6000,12000),(12000,60000),(60000,400000)):
        j=get("https://search.artsmia.org/classification:Paintings%20AND%20id:["+f"{a}%20TO%20{b}]",params=dict(size=3000)).json()["hits"]["hits"]
        for h in j:
            r=h["_source"]; y=[int(v) for v in re.findall(r"1[4-9]\d\d",str(r.get("dated","")))]
            if r.get("rights_type")!="Public Domain" or r.get("image")!="valid" or r.get("continent")=="Asia" or not y or y[0]>1945: continue
            L.append(dict(id=f"mia{r['id']}",museum="Minneapolis Institute of Art",title=r["title"],artist=r.get("artist",""),y0=min(y),y1=max(y),date=r["dated"],medium=r.get("medium"),img=f"https://1.api.artsmia.org/{r['id']}.jpg",img_full=f"https://1.api.artsmia.org/800/{r['id']}.jpg",page=f"https://collections.artsmia.org/art/{r['id']}",wd="",lic="Public Domain",desc=re.sub("<[^>]+>","",r.get("text") or "")[:600],inv=r.get("accession_number")))
    return list({r["id"]:r for r in L}.values())
def rijks():
    ids=[]; u="https://data.rijksmuseum.nl/search/collection?type=painting&imageAvailable=true"
    while u:
        j=get(u).json(); ids+=[x["id"].split("/")[-1] for x in j["orderedItems"]]; u=(j.get("next") or {}).get("id")
    print("rijks ids",len(ids),flush=True); A={"Accept":"application/ld+json"}; R=lambda i:get(f"https://data.rijksmuseum.nl/{i.split('/')[-1]}",headers=A)
    def txt(o,k):
        z=[]
        def w(v):
            if isinstance(v,dict):
                if v.get("type") in("Name","LinguisticObject","Identifier") and isinstance(v.get("content"),str): z.append(v["content"])
                for q in v.values(): w(q)
            elif isinstance(v,list): [w(q) for q in v]
        w(o.get(k)); return z
    def one(i):
        try:
            o=R(i).json(); v=R(o["shows"][0]["id"]).json(); d=R(v["digitally_shown_by"][0]["id"]).json(); im=d["access_point"][0]["id"]; pr=txt(o,"produced_by"); names=[c["content"] for c in o.get("identified_by",[]) if c.get("type")=="Name"]
            y=[int(x) for x in re.findall(r"\b1[4-9]\d\d\b",json.dumps((o.get("produced_by") or {}).get("timespan",{})))]; inv=next((c["content"] for c in o.get("identified_by",[]) if c.get("type")=="Identifier"),"")
            if not y or min(y)>1945: return None
            return dict(id="rijks"+i,museum="Rijksmuseum",title=(names or [""])[-1],artist=next((x.split(":",1)[-1].split("(")[0].strip() for x in pr if ":" in x),""),y0=min(y),y1=max(y),date=" ".join(map(str,sorted(set(y)))),medium="",img=im.replace("/full/max/","/full/!500,500/"),img_full=im.replace("/full/max/","/full/!1600,1600/"),page=f"https://www.rijksmuseum.nl/en/collection/{inv}",wd=next((e["id"].split("/")[-1] for e in o.get("equivalent",[]) if "wikidata" in e["id"]),""),lic="Public Domain",desc=" | ".join(names)[:400],inv=inv)
        except Exception: return None
    with cf.ThreadPoolExecutor(12) as x: return [r for r in x.map(one,ids) if r]
f=OUT/f"{name}.json"
L=json.loads(f.read_text()) if f.exists() else globals()[name](); f.write_text(json.dumps(L,ensure_ascii=False)); print(name,"fichas",len(L),flush=True)
n={"met":4,"nga":6,"cma":8,"aic":1,"saam":6,"mia":1,"rijks":6}[name]; D=pathlib.Path("datos/img/m"); st=[0,0]
def dl(r):
    o=D/f"{r['id']}.jpg"
    if o.exists(): return
    if name=="aic": time.sleep(.6)
    x=get(r["img"])
    if x and x.headers.get("content-type","").startswith("image"): o.write_bytes(x.content); st[0]+=1
    else: st[1]+=1
    if sum(st)%500==0: print(name,st,time.strftime("%H:%M"),flush=True)
with cf.ThreadPoolExecutor(n) as x: list(x.map(dl,L))
print("FIN",name,st,flush=True)
