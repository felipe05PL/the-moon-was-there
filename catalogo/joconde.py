"""French museums (base Joconde, open licence): sky words in the title, subject or inscription, best when the sheet carries a full date."""
import csv, re, json, sys, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; csv.field_size_limit(10**9)
MES = "janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[uû]t|septembre|octobre|novembre|d[ée]cembre|janv|f[ée]v|avr|juil|sept|oct|nov|d[ée]c|7bre|8bre|9bre|xbre"
DAY = re.compile(rf"\b([0-3]?\d)(?:er)?\s*(?:{MES})\b\.?|\b[0-3]?\d[\s./-]+[01]?\d[\s./-]+(?:1[5-9])?\d\d\b", re.I)
SKY = re.compile(r"clair(?:s)? de lune|\blune\b|nocturne|soleil[- ]couchant|coucher (?:du|de) soleil|soleil levant|lever (?:du|de) soleil|[ée]clipse|com[èe]te|[ée]toil[ée]|cr[ée]puscule|\bnuit\b|pleine lune|v[ée]nus.*ciel|aurore bor[ée]ale", re.I)
MOON = re.compile(r"\blune\b|[ée]clipse|com[èe]te|ciel [ée]toil", re.I); SUN = re.compile(r"soleil", re.I)
out = []; n = 0
with open(R / "datos/museos/joconde/joconde.csv", encoding="utf8", errors="replace", newline="") as f:
    for r in csv.DictReader(f, delimiter="|"):
        n += 1; dom = (r.get("Domaine") or "").lower()
        if not re.search("peinture|dessin|estampe|miniature", dom): continue
        t = " / ".join(r.get(k) or "" for k in ("Titre", "Appellation", "Sujet_Represente", "Precisions_sujets_representes", "Description", "Precisions_inscriptions"))
        ti = " / ".join(r.get(k) or "" for k in ("Titre", "Appellation", "Precisions_inscriptions"))
        if not SKY.search(t): continue
        ins = r.get("Precisions_inscriptions") or ""; day = bool(DAY.search(ins + " " + (r.get("Titre") or "")))
        out.append(dict(id="jo" + r["Reference"], title=r.get("Titre") or r.get("Appellation"), artist=r.get("Auteur"), date=r.get("Millesime_de_creation") or r.get("Periode_de_creation"), museum=(r.get("Nom_officiel_musee") or "") + ", " + (r.get("Ville") or ""), inv=r.get("Numero_inventaire"), subject=r.get("Sujet_Represente"), inscription=ins, place=r.get("Precisions_lieux_creations"), dom=dom, img=r.get("Presence_image"), day=day, moon=bool(MOON.search(t)), sun=bool(SUN.search(t)), intitle=bool(SKY.search(ti)), url="https://pop.culture.gouv.fr/notice/joconde/" + r["Reference"], rights=r.get("Artiste_sous_droits"), pd=r.get("Date_entree_dans_le_domaine_public")))
json.dump(out, open(R / "datos/museos/joconde_cielo.json", "w"), ensure_ascii=False, indent=0)
print(n, "fichas;", len(out), "con cielo;", sum(o["day"] for o in out), "con día;", sum(o["day"] and o["moon"] for o in out), "con día y Luna;", sum(o["day"] and o["moon"] and o["img"] == "oui" for o in out), "con imagen")
