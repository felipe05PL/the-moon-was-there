"""Exporta de Wikidata (vía QLever) los cuadros con imagen y fecha. Fuente: Wikidata, CC0."""
import requests,sys,time,pathlib
OUT=pathlib.Path(__file__).parent.parent/"datos/raw"; OUT.mkdir(parents=True,exist_ok=True)
EP=["https://qlever.dev/api/wikidata","https://qlever.cs.uni-freiburg.de/api/wikidata"]
H={"User-Agent":"paintings-sky-research/0.1 (non-commercial)","Accept":"text/csv"}
P="PREFIX wdt: <http://www.wikidata.org/prop/direct/> PREFIX wd: <http://www.wikidata.org/entity/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> PREFIX wikibase: <http://wikiba.se/ontology#> PREFIX schema: <http://schema.org/> PREFIX skos: <http://www.w3.org/2004/02/skos/core#> "
B="?p wdt:P31 wd:Q3305213 ; wdt:P18 ?img ."
Q={
"base":"SELECT ?p ?img ?d WHERE { %s ?p wdt:P571 ?d . FILTER(YEAR(?d)>=1500 && YEAR(?d)<=1945) }"%B,
"label":"SELECT ?p ?l WHERE { %s ?p rdfs:label ?l . FILTER(LANG(?l)='en') }"%B,
"label_any":"SELECT ?p (SAMPLE(?l) AS ?x) WHERE { %s ?p rdfs:label ?l . FILTER(LANG(?l) IN ('fr','de','nl','es','it','da','sv','no','nb','pl','cs','ru','fi','pt')) } GROUP BY ?p"%B,
"creator":"SELECT ?p ?c WHERE { %s ?p wdt:P170 ?c }"%B,
"creator_info":"SELECT ?c ?l ?b ?e ?n WHERE { { SELECT DISTINCT ?c WHERE { %s ?p wdt:P170 ?c } } ?c rdfs:label ?l . FILTER(LANG(?l)='en') OPTIONAL { ?c wdt:P569 ?b } OPTIONAL { ?c wdt:P570 ?e } OPTIONAL { ?c wikibase:sitelinks ?n } }"%B,
"coll":"SELECT ?p ?k ?l WHERE { %s ?p wdt:P195 ?k . ?k rdfs:label ?l . FILTER(LANG(?l)='en') }"%B,
"genre":"SELECT ?p ?l WHERE { %s ?p wdt:P136 ?g . ?g rdfs:label ?l . FILTER(LANG(?l)='en') }"%B,
"depicts":"SELECT ?p ?l WHERE { %s ?p wdt:P180 ?g . ?g rdfs:label ?l . FILTER(LANG(?l)='en') }"%B,
"sitelinks":"SELECT ?p ?n WHERE { %s ?p wikibase:sitelinks ?n . FILTER(?n>0) }"%B,
"inv":"SELECT ?p ?i WHERE { %s ?p wdt:P217 ?i }"%B,
"url":"SELECT ?p ?u WHERE { %s ?p wdt:P973 ?u }"%B,
"place":"SELECT ?p ?l WHERE { %s { ?p wdt:P1071 ?g } UNION { ?p wdt:P9046 ?g } ?g rdfs:label ?l . FILTER(LANG(?l)='en') }"%B,
"loc_country":"SELECT ?k ?l WHERE { { SELECT DISTINCT ?k WHERE { %s ?p wdt:P195 ?k } } ?k wdt:P17 ?g . ?g rdfs:label ?l . FILTER(LANG(?l)='en') }"%B,
}
for n in (sys.argv[1:] or Q):
    f=OUT/f"wd_{n}.csv"
    if f.exists() and f.stat().st_size>100: print(n,"ya",f.stat().st_size); continue
    for i in range(4):
        try:
            r=requests.get(EP[i%2],params={"query":P+Q[n]},headers=H,timeout=170)
            if r.ok and r.text[:1]!="<" : f.write_bytes(r.content); print(n,r.text.count("\n"),"filas",flush=True); break
            print(n,r.status_code,r.text[:150].replace("\n"," "),flush=True)
        except Exception as e: print(n,repr(e)[:150],flush=True)
        time.sleep(3)
