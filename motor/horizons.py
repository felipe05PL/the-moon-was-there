"""Comet positions from JPL Horizons, as seen from one place. horizons.py <designation> <start> <stop> <step> <lat> <lon> <out>
Returns rows: UT, azimuth, altitude (refracted), elongation, direction of the tail (PsAng: from the comet, away from the Sun, east of north)."""
import sys, pathlib
def fetch(des, a, b, step, lat, lon, out):
    import requests; r = requests.get("https://ssd.jpl.nasa.gov/api/horizons.api", params={"format": "text", "COMMAND": f"'DES={des};CAP{'' if '-' in des else ';NOFRAG'}'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'", "EPHEM_TYPE": "'OBSERVER'", "CENTER": "'coord@399'", "COORD_TYPE": "'GEODETIC'", "SITE_COORD": f"'{lon},{lat},0'", "START_TIME": f"'{a}'", "STOP_TIME": f"'{b}'", "STEP_SIZE": f"'{step}'", "QUANTITIES": "'1,4,9,23,27'", "CSV_FORMAT": "'YES'", "APPARENT": "'REFRACTED'"}, headers={"User-Agent": "paintings-sky-research/0.1"}, timeout=40).text
    pathlib.Path(out).write_text(r); return r
def rows(f):
    """Rows as [date, sun flag, moon flag, RA, Dec, az, alt, ...]; Horizons drops a flag column now and then."""
    r = pathlib.Path(f).read_text(); i = r.find("$$SOE"); out = []
    if i < 0: return out
    for l in r[i + 6:r.find("$$EOE")].strip().splitlines():
        x = [y.strip() for y in l.split(",")]; k = next(n for n, y in enumerate(x) if n and len(y.split()) == 3); out.append([x[0], *(x[1:k] + ["", ""])[:2], *x[k:]])
    return out
if __name__ == "__main__":
    r = fetch(*sys.argv[1:8]); i = r.find("$$SOE"); print(r[max(0, i - 260):i + 260] if i > 0 else r[:900])
