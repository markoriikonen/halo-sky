"""Country borders as each country draws them (Natural Earth "point-of-view" versions), for the Displays map.

Natural Earth draws de facto borders; its point-of-view (POV) versions follow the borders prescribed by a
country's own law. The viewer shows a visitor the version of the country their time zone belongs to, and the
de facto borders (viewer/countries50.json) to everyone else.

  1. download the POV files, for example (31 of them; China also has its South China Sea line):
       https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_countries_chn.geojson
       https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_admin_0_boundary_lines_maritime_indicator_chn.geojson
  2. python3 viewer/borders_pov_build.py <folder with the downloads> <mapshaper command>
     writes viewer/borders_pov/<code>.json (simplified TopoJSON, about 230 kB each) and viewer/borders_pov/tz.json
     (IANA time zone -> code). build_page.py copies them into the site.
"""
import json, subprocess, sys, tempfile
from pathlib import Path

POV = {"arg": "AR", "bdg": "BD", "bra": "BR", "chn": "CN", "deu": "DE", "egy": "EG", "esp": "ES", "fra": "FR", "gbr": "GB",
       "grc": "GR", "idn": "ID", "ind": "IN", "isr": "IL", "ita": "IT", "jpn": "JP", "kor": "KR", "mar": "MA", "nep": "NP",
       "nld": "NL", "pak": "PK", "pol": "PL", "prt": "PT", "pse": "PS", "rus": "RU", "sau": "SA", "swe": "SE", "tur": "TR",
       "twn": "TW", "ukr": "UA", "usa": "US", "vnm": "VN"}
# old names of time zones that browsers may still report
ALIAS = {"Asia/Calcutta": "IN", "Asia/Chongqing": "CN", "Asia/Chungking": "CN", "Asia/Harbin": "CN", "PRC": "CN", "Asia/Saigon": "VN",
         "Asia/Katmandu": "NP", "Asia/Dacca": "BD", "Europe/Kiev": "UA", "ROC": "TW", "ROK": "KR", "Japan": "JP", "Israel": "IL",
         "Turkey": "TR", "Egypt": "EG", "GB": "GB", "Portugal": "PT", "Poland": "PL", "W-SU": "RU", "Asia/Tel_Aviv": "IL",
         "US/Eastern": "US", "US/Central": "US", "US/Mountain": "US", "US/Pacific": "US", "US/Alaska": "US", "US/Hawaii": "US",
         "America/Buenos_Aires": "AR", "America/Indianapolis": "US", "Asia/Ujung_Pandang": "ID", "Europe/Belfast": "GB"}

src, mapshaper = Path(sys.argv[1]), sys.argv[2]
out = Path(__file__).parent / "borders_pov"; out.mkdir(exist_ok=True)
for code in POV:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "b.json"
        subprocess.run([mapshaper, str(src / f"ne_10m_admin_0_countries_{code}.geojson"), "-simplify", "4%", "keep-shapes",
                        "-filter-fields", "NAME", "-o", "format=topojson", "quantization=100000", str(t)], check=True, capture_output=True)
        topo = json.loads(t.read_text())
        mar = src / f"ne_10m_admin_0_boundary_lines_maritime_indicator_{code}.geojson"
        if mar.exists():                       # the claimed sea line (China's South China Sea line)
            m = Path(tmp) / "m.json"
            subprocess.run([mapshaper, str(mar), "-simplify", "10%", "-filter-fields", "NOTE", "-o", "format=geojson", "precision=0.001", str(m)], check=True, capture_output=True)
            topo["sea"] = [f["geometry"] for f in json.loads(m.read_text())["features"]]
    (out / f"{code}.json").write_text(json.dumps(topo, separators=(",", ":")))
    print(code, (out / f"{code}.json").stat().st_size)

cc2pov = {v: k for k, v in POV.items()}
tz = {}
for line in Path("/usr/share/zoneinfo/zone.tab").read_text().splitlines():
    if line.startswith("#"): continue
    cc, _, zone = line.split("\t")[:3]
    if cc in cc2pov: tz[zone] = cc2pov[cc]
for zone, cc in ALIAS.items(): tz[zone] = cc2pov[cc]
(out / "tz.json").write_text(json.dumps(tz, sort_keys=True, separators=(",", ":")))
print(len(tz), "time zones")
