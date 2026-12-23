"""Which paintings of the catalogue could show a sky at all. Portraits, still lifes, nudes, interiors and religious or mythological scenes are left out, by genre or by title,
unless the title names a Moon, a night or a sunset. Writes datos/con_cielo.parquet and prints the counts used on the home page."""
import pandas as pd
g = pd.read_parquet("datos/catalogo.parquet"); gen = g.genre.fillna("").str.lower(); t = (g.title.fillna("") + " | " + g.title_alt.fillna("")).str.lower()
LAND = r"landscape|marine|cityscape|veduta|seascape|nocturne|\briver|architectur"
NO_G = r"portrait|still life|nude|abstract|interior|religio|mytholog|allegor|floral|flower|botanical|bodeg|vanitas|miniature|tronie|sacred|icon\b"
NO_T = (r"portrait|portret|portr[æa]t|portrett|portr[äa]tt|bildnis|retrato|ritratto|autorretrato|autoritratto|still[- ]?life|stilleben|stilleven|stillleben|opstilling|nature morte|natura morta|bodeg[oó]n|martwa natura|"
        r"madonna|virgin and child|vierge|virgen|jungfrau|crucifi|kreuzig|annunciat|annunciaz|verk[üu]ndigung|holy family|heilige familie|sagrada familia|sacra famiglia|piet[aà]\b|ecce homo|lamentation|adoration of|anbetung|"
        r"\bnude\b|\bnu\b|\bakt\b|flower|blumen|bloemen|fleurs|flores|\bhead of|kopf|t[êe]te d|study of a (?:man|woman|head|girl|boy)|venus and|\bvanitas\b|altarpiece|triptych")
land = gen.str.contains(LAND); out = ~land & ~g.kw.astype(bool) & (gen.str.contains(NO_G) | t.str.contains(NO_T)); k = g[~out].assign(paisaje=land[~out]); k.to_parquet("datos/con_cielo.parquet")
m = pd.read_parquet("datos/wikiart_meta.parquet"); seen = set(m[m.id.isin(set(pd.read_parquet("datos/puntos_wikiart.parquet").id))].qid.dropna()) | set(pd.read_parquet("datos/puntos_museos.parquet").id) | set(pd.read_parquet("datos/puntos_commons.parquet").id)
print("catalogo", len(g), "| fuera", int(out.sum()), "| quedan", len(k), "| vistos", int(k.p.isin(seen).sum()), "| paisajes", int(k.paisaje.sum()), "vistos", int((k.paisaje & k.p.isin(seen)).sum()), "| sin genero", int((k.genre.fillna("") == "").sum()))
if __name__ == "__main__":
    print("fuera:", g[out].sample(9, random_state=2).title.str[:38].tolist()); print("quedan sin genero:", k[k.genre.fillna("") == ""].sample(14, random_state=2).title.str[:38].tolist())
