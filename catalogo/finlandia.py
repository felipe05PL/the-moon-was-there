"""Finnish National Gallery, open data (kansallisgalleria.fi/api/v1/objects, CC0): works whose title or keywords speak of the Moon, night, sunset or a comet. Writes datos/museos/pal_fng.json and pictures in datos/img/pal/."""
import json,re,time,pathlib,requests,io,sys,collections
from PIL import Image
R=pathlib.Path(__file__).resolve().parents[1]
T=re.compile(r"kuutamo|\bkuu\b|kuun(valo|sirp|nous)|auringonlasku|auringonnousu|iltarusko|aamurusko|pyrstötäht|komeet|månsken|månljus|\bmånen?\b|solnedgång|soluppgång|aftonrodnad|moonlight|\bmoon|\bnight\b|sunset|sunrise|twilight|nocturn|\bdusk|\bdawn|comet|revontul|norrsken|yömaisema|\böinen|\byö\b|tähtitaivas|eclipse",re.I)
KW=re.compile(r"^(kuu|kuutamo|kuunsirppi|täysikuu|auringonlasku|auringonnousu|yö|tähtitaivas|tähdet|komeetat|pyrstötähdet|revontulet|auringonpimennys|iltarusko|aamurusko)$",re.I)
W={}; buf=[]
for l in open(R/"datos/museos/fng_raw.json",encoding="utf8"):
    if l.startswith("  {"): buf=[]
    buf.append(l)
    if not l.startswith("  }"): continue
    try: o=json.loads("".join(buf).rstrip().rstrip(","))
    except Exception: continue
    if (o.get("category") or {}).get("categoryId")!="artwork": continue
    ti=o.get("title") or {}; ti=ti if isinstance(ti,dict) else {"en":str(ti)}; k=[str(q.get("fi")) for q in o.get("keywords") or []]
    if not (T.search(" ".join(str(v) for v in ti.values())) or any(KW.match(q) for q in k)): continue
    m=[q for q in o.get("multimedia") or [] if q.get("license")=="CC0" and q.get("jpg")]; y=o.get("yearFrom") or o.get("yearTo"); y=int(str(y)[:4]) if re.match(r"\d{4}",str(y or "")) else None
    p=[q for q in o.get("people") or [] if "rtist" in str((q.get("role") or {}).get("en")) or not q.get("role")] or (o.get("people") or [{}])
    cl=" ".join(str(c.get("en")) for c in o.get("classifications") or []); mt=" ".join(str(c.get("en")) for c in o.get("materials") or [])
    if not m or (y and y>1945) or re.search("photograph|video|film|coin|medal|sculpt",cl,re.I): continue
    a=p[0]; d=a.get("deathYear")
    if d and d>1955: continue
    W[f"fng{o['objectId']}"]=dict(id=f"fng{o['objectId']}",museum=str((o.get("responsibleOrganisation") or "Finnish National Gallery")),title=ti.get("en") or ti.get("sv") or ti.get("fi") or "",artist=f"{a.get('firstName') or ''} {a.get('familyName') or ''}".strip(),y0=y,y1=o.get("yearTo") or y,date=str(y or ""),medium=(cl+" "+mt)[:90],img="https://kokoelma.kansallisgalleria.fi"+(m[0]["jpg"].get("1000") or m[0]["jpg"].get("500")),page=f"https://kokoelma.kansallisgalleria.fi/en/object/{o['objectId']}",desc="; ".join(k)[:300],lic="CC0",inv=o.get("inventoryNumber"))
print(len(W),"works;",collections.Counter(w["artist"] for w in W.values()).most_common(25)); json.dump(W,open(R/"datos/museos/pal_fng.json","w"),ensure_ascii=False)
if len(sys.argv)<2: sys.exit()
S=requests.Session(); S.headers["User-Agent"]="paintings-sky-research/0.1 (non-commercial research script)"; n=0;b=0
for w in W.values():
    o=R/f"datos/img/pal/{w['id']}.jpg"
    if o.exists(): n+=1; continue
    try: r=S.get(w["img"],timeout=30); im=Image.open(io.BytesIO(r.content)).convert("RGB"); im.thumbnail((1200,1200)); im.save(o,quality=90); n+=1
    except Exception as e: b+=1; print(w["id"],repr(e)[:80],flush=True)
    time.sleep(.5)
    if b>15 and n<5: print("stop"); break
print("FIN",n,b)
