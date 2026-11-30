"""Place list for the Halo Display Log: lets the Log fill in latitude and longitude from the place and country.

Sources (on the Log page as files by first letter of the country code, loaded only when such a country is entered):
  - the countries-states-cities database by Darshan Gada (via the npm package country-state-city; ODbL 1.0), about 150,000
    places with their state or province, plus the states themselves
  - GeoNames places of over 1000 people (via the pip package reverse_geocoder; CC BY 4.0), for places the first lacks
usage: python3 displays/places_build.py <country-state-city lib/assets folder> <rg_cities1000.csv>
writes displays/places/<first letter of the country code>.json ({code: [[name, state, lat, lon, is_region], …]}) and displays/places/countries.json (name -> code).
"""
import csv, json, math, re, sys, unicodedata
from pathlib import Path

A, RG = Path(sys.argv[1]), sys.argv[2]
out = Path(__file__).parent / "places"; out.mkdir(exist_ok=True)
def norm(n): return re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).strip()
def km(a, b, c, d): return 6371 * math.acos(min(1, math.sin(math.radians(a)) * math.sin(math.radians(c)) + math.cos(math.radians(a)) * math.cos(math.radians(c)) * math.cos(math.radians(d - b))))

states = json.load(open(A / "state.json", encoding="utf-8"))
SN = {(s["countryCode"], s["isoCode"]): s["name"] for s in states}
by = {}
for name, cc, sc, lat, lon in json.load(open(A / "city.json", encoding="utf-8")):
    by.setdefault(cc, []).append([name, SN.get((cc, sc), ""), round(float(lat), 4), round(float(lon), 4), 0])
for s in states:
    if s.get("latitude") and s.get("longitude"):
        by.setdefault(s["countryCode"], []).append([s["name"], "", round(float(s["latitude"]), 4), round(float(s["longitude"]), 4), 1])
# GeoNames places the first source lacks (none of the same name within 10 km)
added = 0
idx = {}
for cc, rows in by.items():
    for r in rows: idx.setdefault((cc, norm(r[0])), []).append(r)
for r in csv.DictReader(open(RG, encoding="utf-8")):
    cc, la, lo = r["cc"], float(r["lat"]), float(r["lon"])
    near = idx.get((cc, norm(r["name"])), [])
    if any(km(la, lo, x[2], x[3]) < 10 for x in near): continue
    st = next((s for (c2, _), s in SN.items() if c2 == cc and norm(s) == norm(r["admin1"])), r["admin1"])
    row = [r["name"], st, round(la, 4), round(lo, 4), 0]
    by.setdefault(cc, []).append(row); idx.setdefault((cc, norm(r["name"])), []).append(row); added += 1
for f in out.glob("*.json"): f.unlink()
chunks = {}
for cc, rows in by.items():
    rows.sort(key=lambda x: norm(x[0]))
    chunks.setdefault(cc[0], {})[cc] = rows
for letter, d in chunks.items():      # one file per first letter of the country code, so the page has few files
    (out / f"{letter}.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
# country names -> code: the flag list's names plus common other spellings, and the places' own countries
here = Path(__file__).resolve().parent.parent / "viewer"
C = {norm(c["name"]): c["code"].upper() for c in json.load(open(here / "countries_iso.json", encoding="utf-8"))}
for c in json.load(open(A / "country.json", encoding="utf-8")): C.setdefault(norm(c["name"]), c["isoCode"])
C.update({"us": "US", "usa": "US", "united states": "US", "uk": "GB", "great britain": "GB", "england": "GB", "scotland": "GB",
          "wales": "GB", "czechia": "CZ", "korea": "KR", "south korea": "KR", "ivory coast": "CI", "the netherlands": "NL",
          "holland": "NL", "russia": "RU", "mexico": "MX", "taiwan": "TW", "iran": "IR", "vietnam": "VN", "bolivia": "BO", "venezuela": "VE"})
(out / "countries.json").write_text(json.dumps(C, ensure_ascii=False, sort_keys=True, separators=(",", ":")), encoding="utf-8")
print(sum(len(r) for r in by.values()), "places in", len(by), "countries;", added, "from GeoNames")
