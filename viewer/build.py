"""
build.py  -  assemble the Halo Sky Fingerprints viewer

Run:   python build.py <fingerprints.json.gz> <layer_windows folder> <season.json.gz> <output folder> [koppen folder]

Writes <output folder>/index.html and data/*.js (the gzipped JSON files, base64-encoded
inside small scripts, because the Claude artifact host serves only certain file types).
The output folder can be published as a Claude artifact or on any static web host.
"""
import sys, os, base64, glob
from pathlib import Path

here = Path(__file__).parent
fp, wdir, season, out = sys.argv[1:5]
os.makedirs(os.path.join(out, "data"), exist_ok=True)
t = (here / "template.html").read_text(encoding="utf-8").replace("__LAND__", (here / "land.json").read_text())
t = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
     '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + t + "\n</html>\n")
Path(out, "index.html").write_text(t, encoding="utf-8")

def js(src, name, var):
    Path(out, "data", name).write_text(f'window.{var}="' + base64.b64encode(Path(src).read_bytes()).decode() + '";\n')

js(fp, "fingerprints.js", "FP_DATA")
js(os.path.join(wdir, "index.json.gz"), "layer_index.js", "FP_LINDEX")
for p in sorted(glob.glob(os.path.join(wdir, "w_*.json.gz"))):
    b = os.path.basename(p)[:-8]
    js(p, b + ".js", "FP_W_" + b[2:])
# all-hours temperature windows, from the folder next to the daylight one (layer_windows_all)
wall = wdir.rstrip("/\\") + "_all"
for p in sorted(glob.glob(os.path.join(wall, "w_*.json.gz"))):
    b = os.path.basename(p)[:-8]
    js(p, "w_all_" + b[2:] + ".js", "FP_WA_" + b[2:])
js(season, "season.js", "FP_SEASON")
# twilight and night counts (loaded by the page only when chosen), next to the daylight files
for base, var in ((fp, "FP_DATA"), (season, "FP_SEASON")):
    for cls in ("twilight", "night"):
        extra = Path(str(base).replace(".json.gz", f"_{cls}.json.gz"))
        if extra.exists():
            js(extra, Path(base).name.replace(".json.gz", f"_{cls}.js"), f"{var}_{cls.upper()}")
# mid x high in 10 % steps by low-cloud class (loaded only when that source is chosen)
for cls in ("", "_twilight", "_night"):
    mh = Path(str(fp).replace(".json.gz", f"_mh{cls}.json.gz"))
    if mh.exists():
        js(mh, f"fingerprints_mh{cls}.js", "FP_MH" + cls.upper())
# season tests (openmeteo_season_checks.py), next to the season file
chk = Path(season).parent / "season_checks.json.gz"
if chk.exists():
    js(chk, "season_checks.js", "FP_CHECKS")
# year-by-year files for the pop-up: season_years/ next to the season file
ydir = Path(season).parent / "season_years"
if ydir.exists():
    import shutil
    shutil.rmtree(Path(out, "data", "years"), ignore_errors=True)
    os.makedirs(os.path.join(out, "data", "years"))
    js(ydir / "index.json.gz", "years/index.js", "FP_YIDX")
    for b in sorted(ydir.glob("y_*.bin")):
        js(b, f"years/{b.stem}.js", "FP_Y_" + b.stem[2:])
print("built", out)

# detailed coastline (1:10 million, simplified), loaded by the page only when zoomed in
land10 = here / "land10.json"
if land10.exists():
    Path(out, "data", "land10.js").write_text("window.FP_LAND10=" + land10.read_text() + ";\n")

# country borders (Natural Earth 1:50 million, from the world-atlas package)
borders = here / "countries50.json"
if borders.exists():
    Path(out, "data", "borders.js").write_text("window.FP_BORDERS=" + borders.read_text() + ";\n")

# Köppen-Geiger layer: legend, tile index and site classes in one small script; images copied as files
kgdir = Path(sys.argv[5]) if len(sys.argv) > 5 else None
if kgdir and kgdir.exists():
    import json, shutil
    leg = json.loads((kgdir / "legend.json").read_text(encoding="utf-8"))
    tiles = {k: json.loads((kgdir / f"{k}.json").read_text()) for k in ("kg1", "kg2")}
    sites = json.loads((kgdir / "koppen_sites.json").read_text(encoding="utf-8"))
    Path(out, "data", "koppen.js").write_text("window.FP_KOPPEN=" + json.dumps({"legend": leg, "tiles": tiles, "sites": sites}, ensure_ascii=False) + ";\n", encoding="utf-8")
    dst = Path(out, "data", "kg"); shutil.rmtree(dst, ignore_errors=True); dst.mkdir(parents=True)
    shutil.copy(kgdir / "kg0.png", dst / "kg0.png")
    for k in ("kg1", "kg2"): shutil.copytree(kgdir / k, dst / k)

# the page itself is finished by build_page.py: news, borders by point of view and the Spanish words
import subprocess
subprocess.run([sys.executable, str(here / "build_page.py"), out], check=True)
