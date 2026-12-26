"""Lockwood de Forest (1850-1932) wrote the day on his oil sketches: eleven with a Moon or moonlight, besides the Luxor one already in the first list. Also Hasui's Lake Kamo, 16 August 1921.
Read first (diary, 26 Dec 2026), computed second. Adds casos/investigacion/fechados_por_el_autor_8.json and works_8. Run motor.fechados afterwards."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[1]; O = json.load(open(R / "datos/raw/deforest/lista.json")); O["Moonrise York Harbor, Maine, Aug. 12, 1906"] = dict(page="https://www.sullivangoss.com/artists/lockwood-de-forest-1850-1932"); G = "https://www.sullivangoss.com"
YH = ("York Harbor, Maine", 43.13, -70.64, False); GO = "written by the artist, read by the gallery"
W = [("Moonlight Over Rocky Shoreline, Oct. 26, 1874.", "1874-10-26", ("Rocky shore, probably New England", 41.3, -72.5, True), "round", None, "Complete disc over a low shore, dark sky"),
 ("Moonrise, Montecito, CA, Dec 13, 1905", "1905-12-13", ("Montecito, California", 34.43, -119.63, False), "round", None, "Complete disc with a halo"),
 ("Full Moon Over York Harbor, Maine, Aug 5, 1906", "1906-08-05", YH, "round", None, "Complete orange disc over the sea"),
 ("Moonrise York Harbor, Maine, Aug. 12, 1906", "1906-08-12", YH, "round", None, "Complete orange disc, just risen from the sea"),
 ("Moon Above Still Sea, York Harbor, Maine, September 2, 1906", "1906-09-02", YH, "round", None, "Complete disc among clouds, over the sea"),
 ("Soft Moonlight on Desert & Mountains, Feb. 27, 1907.", "1907-02-27", ("Desert near Palm Springs, California", 33.83, -116.55, True), "moonlight", None, "Bright moonlight, no Moon in the picture"),
 ("Waxing Crescent Moon Over Bay, Aug 15, 1907.", "1907-08-15", ("A bay, probably in Maine", 43.13, -70.64, True), "crescent", "right", "Thick crescent, lit on the lower right"),
 ("Moon Behind Small, Single Cloud, Sept. 16, 1907", "1907-09-16", ("The sea, probably in Maine", 43.13, -70.64, True), "moonlight", None, "Moon almost hidden by one small cloud"),
 ("Summer Moonlight Over Ocean, Jul. 3, 1909", "1909-07-03", ("The sea, probably in Maine", 43.13, -70.64, True), "round", None, "Complete disc over the sea, pale sky"),
 ("Daylight Full Moon with Reflection, Sept. 3, 1910.", "1910-09-03", ("A lake with pines, place not named", 44.0, -71.0, True), "round", None, "Pale round disc in a warm, bright sky"),
 ("Moonset Off Monterey Coast, October 18, 1910.", "1910-10-18", ("Monterey, California", 36.6, -121.93, False), "round", None, "Complete orange disc, low over the sea")]
L, F8 = [], []
for k, d, (pl, la, lo, asm), kind, side, text in W:
    i = "deforest-" + d; t = k.rsplit(", " + k.split(", ")[-2], 1)[0] if k.count(",") > 1 else k
    L.append(dict(id=i, title=t.strip(" ."), artist="Lockwood de Forest", museum="Sullivan Goss gallery, Santa Barbara", page_url=O[k]["page"], date_iso=d, date_basis=GO, place=pl, lat=la, lon=lo, assumption=asm, local_image=None, licence=None)); F8.append([i, kind, side, None, text])
L.append(dict(id="hasui-lake-kamo-1921", title="Moonlight over Lake Kamo, Sado", artist="Kawase Hasui", museum="Minneapolis Institute of Art", inventory="2002.161.66.1", page_url="https://collections.artsmia.org/art/62483", date_iso="1921-08-16", date_basis="printed in the margin", place="Lake Kamo, Sado, Japan", lat=38.07, lon=138.44, local_image="datos/img/casos/hasui-lake-kamo-1921.jpg", licence="Public domain")); F8.append(["hasui-lake-kamo-1921", "moonlight", None, None, "Bright moonlight, no Moon in the picture"])
if __name__ == "__main__":
    json.dump(L, open(R / "casos/investigacion/fechados_por_el_autor_8.json", "w"), indent=1, ensure_ascii=False); f = R / "casos/fechados_a_ciegas.json"; B = json.load(open(f)); B["works_8"] = F8; B["frozen_at_8"] = "26 December 2026, before computing any of these Moons"; json.dump(B, open(f, "w"), indent=1, ensure_ascii=False)
    from PIL import Image; a = Image.open(R / "datos/img/m50/mia/62483.jpg").convert("RGB"); a.save(R / "datos/img/casos/hasui-lake-kamo-1921.jpg", quality=90); print([x["title"] for x in L])
