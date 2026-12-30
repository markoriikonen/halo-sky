"""Place names for the Atlas search: when a search finds no display, the map goes to the place the search names.

Sources:
  - GeoNames cities of over 15,000 people, with their populations and their names in Latin script
    (via the pip package geonamescache; GeoNames, CC BY 4.0)
  - the states and regions of the Log's place list (displays/places, from the countries-states-cities database
    by Darshan Gada, ODbL 1.0)
  - country names: the Log's list (displays/places/countries.json) and viewer/iso_numeric.json; the page adds
    the English and Spanish names its browser knows
usage: python3 viewer/geo_build.py
writes viewer/geo/<first letter>.json ({normalized name: [[label, lat, lon, cc, population], ...]}, most people first;
a state or region has population -1) and viewer/geo/countries.json ({normalized name: cc}, {cc: ISO numeric}).
"""
import json, re, unicodedata
from pathlib import Path
import geonamescache

here = Path(__file__).resolve().parent
out = here / "geo"; out.mkdir(exist_ok=True)
def norm(n): return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower())).strip()
def latin(s): return all(ord(ch) < 0x250 or ch in "ʻʼ’ʹ" for ch in s)

idx = {}
def add(key, row):
    if not key or len(key) > 40: return
    rows = idx.setdefault(key, [])
    if any(r[3] == row[3] and abs(r[1] - row[1]) < .3 and abs(r[2] - row[2]) < .3 for r in rows): return   # the same place again
    rows.append(row)

for c in geonamescache.GeonamesCache().get_cities().values():
    row = [c["name"], round(c["latitude"], 3), round(c["longitude"], 3), c["countrycode"].lower(), int(c["population"])]
    keys = {norm(c["name"])} | {norm(a) for a in c["alternatenames"] if latin(a) and len(a) <= 40}
    for k in keys: add(k, row)
for f in sorted((here.parent / "displays" / "places").glob("[A-Z].json")):
    for cc, rows in json.load(open(f, encoding="utf-8")).items():
        for name, _, lat, lon, region in rows:
            if region: add(norm(name), [name, round(lat, 3), round(lon, 3), cc.lower(), -1])

chunks = {}
for k, rows in idx.items():
    rows.sort(key=lambda r: -r[4] if r[4] >= 0 else -150000)      # a region ranks as a town of 150,000 people
    chunks.setdefault(k[0] if k[0].isalpha() else "_", {})[k] = rows[:6]
for f in out.glob("*.json"): f.unlink()
for letter, d in chunks.items():
    (out / f"{letter}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8")
names = {norm(k): v.lower() for k, v in json.load(open(here.parent / "displays" / "places" / "countries.json", encoding="utf-8")).items()}
iso = json.load(open(here / "iso_numeric.json", encoding="utf-8"))
(out / "countries.json").write_text(json.dumps({"names": names, "iso": iso}, separators=(",", ":"), sort_keys=True), encoding="utf-8")
print(len(idx), "names in", len(chunks), "files,", sum(f.stat().st_size for f in out.glob("*.json")) // 1024, "KB")
