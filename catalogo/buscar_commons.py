"""Search Commons for a free file. Usage: buscar_commons.py "query" ["query" ...]"""
import json, sys, time, urllib.request, urllib.parse as U
H = {"User-Agent": "paintings-sky-research/0.1"}
def api(**k):
    r = urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + U.urlencode(dict(k, format="json")), headers=H); time.sleep(1); return json.load(urllib.request.urlopen(r, timeout=20))
if __name__ == "__main__":
    for q in sys.argv[1:]:
        print("##", q)
        g = api(action="query", generator="search", gsrsearch=q, gsrnamespace=6, gsrlimit=7, prop="imageinfo", iiprop="size|extmetadata", iiextmetadatafilter="LicenseShortName")
        if "error" in g: sys.exit("stop: " + g["error"]["code"])
        for x in sorted(g.get("query", {}).get("pages", {}).values(), key=lambda x: x["index"]):
            i = x["imageinfo"][0]; print("   ", x["title"][5:], "|", i["width"], i["height"], "|", i.get("extmetadata", {}).get("LicenseShortName", {}).get("value"))
