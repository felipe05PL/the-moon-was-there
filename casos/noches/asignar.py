"""Which famous night does each picture show? Titles only: nobody looks at the Moon here. Writes casos/noches/cuadros.json."""
import json, re, pathlib, pandas as pd
R = pathlib.Path(__file__).resolve().parents[2]
RULES = [("rousseau-1794", r"Mausol[ée]e provisoire"), ("moonlight-battle-1780", r"Moonlight Battle.*(?:Vincent|178)"), ("nile-1798", r"Battle of the Nile|L'Orient|abukir|deck at the battle of the Nile"), ("chesme-1770", r"Ches[mh]|Chesma"),
 ("copenhagen-1807-b", r"3(?:rd)? and 4|3 og 4"), ("copenhagen-1807-c", r"4 and 5 September 1807"), ("copenhagen-1807", r"Copenhagen.*(?:1807|Bombard)|bombard.*Copenhagen|Most Terrible Night"), ("hibernia-comet-1814", r"Hibernia"), ("sinope-1853", r"Battle of Sinop|^Sinop\b"),
 ("slaak-1631", r"Slaak"), ("molodechno-1812", r"Molod"), ("marghera-1849", r"Marghera"), ("schleswig-1848", r"Schleswig"), ("phoenix-1780", r"Phoenix at Night"), ("gibraltar-1782", r"Floating Batter|Spanish floating|Gibraltar, September 1782"), ("navarino-1827", r"Navarino on Oct|Battle of Navarino|Bataille de Navarin"),
 ("algiers-1816", r"Algiers"), ("delaware-1776", r"Crossing the Delaware"), ("burke-wills-1861", r"Burke, Wills"), ("bourget-1870", r"Bourget"), ("dannevirke-1864", r"Dannevirke"), ("dybbol-1864", r"Dybb"), ("holmes-1666", r"Holmes's Bonfire"), ("palembang-1821", r"Palembang"), ("sveaborg-1855", r"Sveaborg"), ("lavery-1918", r"German Delegates"),
 ("parliament-1834", r"Houses? of (?:Lords|Parliament|Commons)"), ("great-fire-1666", r"Great Fire of London"), ("drury-lane-1809", r"Drury Lane"), ("new-york-1835", r"Great Fire in N"), ("hamburg-1842", r"Fire of Hamburg"), ("foire-st-germain-1762", r"Foire Saint-Germain"), ("opera-1781", r"Op[ée]ra.*juin 1781|Fire of the Op[ée]ra"),
 ("chambre-comptes-1737", r"Chambre des comptes"), ("ambigu-1827", r"Ambigu"), ("commune-1871", r"Commune"), ("feb-1848", r"23 au 24 f[ée]vrier"), ("pantheon-1830", r"Panth[ée]on, dans la nuit"), ("zeppelin-1916", r"zeppelin"), ("notre-dame-1848", r"10 d[ée]cembre 1848"), ("nation-1899", r"place de la Nation"),
 ("amsterdam-1652", r"(?:City|town) hall of Amsterdam|Fire in the Old City Hall"), ("anthonisdijk-1651", r"Anthonisd|Breach of a Dyke"), ("antwerp-1576", r"Antwerp Town Hall"), ("san-marcuola-1789", r"San Marcuola"), ("vesuvius-1771", r"Vesuvius,? (?:14th|1771)"), ("vesuvius-1774", r"Vesuvius.*1774"), ("vesuvius-1820", r"Vesuvius, 1820"),
 ("soufriere-1812", r"Soufri"), ("chartres-1836", r"Chartres"), ("stuwer-1833", r"Stuwer"), ("dam-1834", r"feest op de Dam"), ("titanic-1912", r"Titanic"), ("stockholm-1697", r"Royal Palace, Stockholm"), ("mechelen-1546", r"Zandpoort"), ("aurora-1838", r"Nordlyset"), ("meteors-1913", r"Meteoric"),
 ("droits-1797", r"Droits de l'Homme"), ("gordon-1780", r"Gordon Riots"), ("sacile-1917", r"Sacile")]
d = pd.concat([pd.read_parquet(R / "datos/noches.parquet"), pd.read_parquet(R / "datos/con_fecha.parquet")]); d = d.drop_duplicates("p"); out = []
for r in d.itertuples():
    t = r.title if isinstance(r.title, str) and r.title else (r.title_alt if isinstance(r.title_alt, str) and r.title_alt else re.sub(r"\.\w+$", "", r.file or "")); every = " ".join(str(x) for x in (r.title, r.title_alt, r.file))
    k = next((k for k, x in RULES if re.search(x, every, re.I)), None)
    out.append(dict(id=r.p, event=k, title=t, artist=r.artist if isinstance(r.artist, str) and r.artist else None, year=int(r.y1) if r.y1 == r.y1 else None, museum=r.museum if isinstance(r.museum, str) else None, commons_file=r.file))
(R / "casos/noches/cuadros.json").write_text(json.dumps(out, indent=0, ensure_ascii=False))
if __name__ == "__main__":
    import collections; n = collections.Counter(o["event"] for o in out); print({k: v for k, v in n.items() if k}); N = set(pd.read_parquet(R / "datos/noches.parquet").p); print("sin suceso:", [(o["id"], o["title"][:60]) for o in out if not o["event"] and o["id"] in N])
