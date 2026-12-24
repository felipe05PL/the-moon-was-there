"""Night words, in the languages of the museums, asked to Europeana (openly licensed pictures only).
Writes datos/museos/pal_europeana.json. Pictures are fetched later, only for works we have not seen."""
import requests,time,json,re,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[1]; S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"
W="""moonlight moonrise moonlit "full moon" nocturne sunset sunrise twilight comet "solar eclipse" "starry night" måneskin maaneskin måneskinn måneskinsaften solnedgang aftenstemning månsken månsken solnedgång månuppgång
kuutamo auringonlasku mondschein mondnacht mondaufgang sonnenuntergang sonnenaufgang abenddämmerung sonnenfinsternis komet maanlicht maneschijn "bij maanlicht" zonsondergang zonsopgang komeet
"clair de lune" "effet de lune" "lever de lune" "coucher de soleil" "soleil couchant" crépuscule comète "chiaro di luna" "notte lunare" tramonto notturno plenilunio "luz de luna" "claro de luna" nocturno "puesta de sol" luar "noc księżycowa" księżyc zachód holdfény holdvilág naplemente
"měsíční noc" měsíc "západ slunce" "mesačná noc" "západ slnka" mesečina kuuvalge kuutõus päikeseloojang mėnesiena mēnessnakts φεγγάρι""".replace("\n"," ")
W=[a or b for a,b in re.findall(r'("[^"]+")|(\S+)',W)]; W=list(dict.fromkeys(W)); f=lambda v:(v[0] if isinstance(v,list) and v else v) or ""
O={}; t0=time.time()
for w in W:
    cur="*"; n=0
    while cur and n<600:
        r=None
        for k in range(3):
            try: r=S.get("https://api.europeana.eu/record/v2/search.json",params=dict(wskey="api2demo",query=f"title:{w}",qf=["TYPE:IMAGE","contentTier:(2 OR 3 OR 4)"],reusability="open",media="true",rows=100,cursor=cur,profile="rich"),timeout=40); break
            except requests.RequestException: time.sleep(3)
        if r is None or r.status_code!=200: print(w,"error",r and r.status_code,flush=True); break
        j=r.json(); 
        for x in j.get("items",[]):
            ty=" ".join(str(q) for l in x.get("edmConceptLabel",[]) for q in l.values())+" "+json.dumps(x.get("dcTypeLangAware",{}),ensure_ascii=False)
            O[x["id"]]=dict(id="eu"+re.sub(r"\W","",x["id"])[-22:],eid=x["id"],title=f(x.get("title")),title_en=f((x.get("dcTitleLangAware") or {}).get("en")),artist=f((x.get("dcCreatorLangAware") or {}).get("en")) or f(x.get("dcCreator")),date=" ".join(map(str,x.get("year",[]) or [])),museum=f(x.get("dataProvider")),country=f(x.get("country")),lic=f(x.get("rights")),img=f(x.get("edmIsShownBy")),prev=f(x.get("edmPreview")),page=f(x.get("edmIsShownAt")),desc=str(f(x.get("dcDescription")))[:400],place=str(f(x.get("dctermsSpatial"))),type=ty[:300],word=w)
        n+=len(j.get("items",[])); cur=j.get("nextCursor") if len(j.get("items",[]))==100 else None; tot=j.get("totalResults"); time.sleep(.6)
    print(f"{w}: {tot} | acum {len(O)} | {time.time()-t0:.0f} s",flush=True)
    json.dump(list(O.values()),open(R/"datos/museos/pal_europeana.json","w"),ensure_ascii=False)
print("FIN",len(O))
