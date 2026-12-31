"""
build_page.py  -  rewrite only the viewer page (index.html) from template.html, leaving the data files alone

Run:   python build_page.py <built viewer folder>

Use it after changing template.html when the data have not changed; build.py does the full build.
"""
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
out = Path(sys.argv[1])
import json, shutil
t = (here / "template.html").read_text(encoding="utf-8").replace("__LAND__", (here / "land.json").read_text())
# news: viewer/news.json (newest first) goes into the page; its photos (viewer/news/) are copied to data/news/
news = json.loads((here / "news.json").read_text(encoding="utf-8"))
news.sort(key=lambda it: it["date"], reverse=True)
for it in news:
    for k in ("text", "text_es"):
        if len(it.get(k, "")) > 1000: print(f"note: news '{it['title']}' {k} is {len(it[k])} characters; the limit is 1000")
    for ph in it.get("photos", []):
        src = here / "news" / ph["file"]
        if not src.exists(): sys.exit(f"news photo missing: {src}")
        (out / "data" / "news").mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, out / "data" / "news" / ph["file"])
# a news item tied to displays ("displays": [ids]) links to their cards, and for each display with a first shows that country's flag with a caption: world first (with ★), national first, or possible national first (faded, with ?)
dj = out / "data" / "displays.js"
if dj.exists():
    s = dj.read_text(encoding="utf-8"); disp = {d["id"]: d for d in json.loads(s[s.index("=") + 1:].rstrip().rstrip(";"))["displays"]}
    for it in news:
        ids = [str(x) for x in it.get("displays", [])]
        if not ids and it.get("display"): ids = [str(it["display"])]
        it["displays"] = [x for x in ids if x in disp]
        missing = [x for x in ids if x not in disp]
        if missing: print(f"note: news '{it['title']}' refers to displays not on the map: {', '.join(missing)}")
        flags = []
        for x in it["displays"]:
            d = disp[x]
            if d.get("cc") and (d.get("novel") or d.get("nfc") or d.get("nfp")):
                kind = "world" if d.get("novel") else "national" if d.get("nfc") else "possible"
                f = {"cc": d["cc"], "country": d.get("country", ""), "kind": kind}
                if f not in flags: flags.append(f)
        it["flags"] = flags[:3]
t = t.replace("__NEWS__", json.dumps(news, ensure_ascii=False))
# country borders as each country draws them (Natural Earth point-of-view versions), chosen by the visitor's time zone
pov = here / "borders_pov"
(out / "data" / "borders").mkdir(parents=True, exist_ok=True)
for f in pov.glob("*.json"):
    if f.name != "tz.json":
        (out / "data" / "borders" / (f.stem + ".js")).write_text("window.FP_BORDERS_POV=" + f.read_text() + ";\n")
t = t.replace("__TZPOV__", (pov / "tz.json").read_text())
# the display data's link carries a short fingerprint of the file, so a browser holding the page's new version also
# fetches the matching data instead of a copy from its cache (GitHub Pages lets browsers keep files for 10 minutes)
import hashlib
_dj = out / "data" / "displays.js"
t = t.replace("__DISPV__", hashlib.sha1(_dj.read_bytes()).hexdigest()[:10] if _dj.exists() else "0")
# place names for the search (viewer/geo, made by viewer/geo_build.py), loaded by the page only when a search finds no display
(out / "data" / "geo").mkdir(parents=True, exist_ok=True)
for f in (out / "data" / "geo").glob("*.json"): f.unlink()
for f in (here / "geo").glob("*.json"): shutil.copy2(f, out / "data" / "geo" / f.name)
# the page's words in Spanish (viewer/i18n/es.json, keyed by the English text); keys starting with _ are notes, not words
es = {k: v for k, v in json.loads((here / "i18n" / "es.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
t = t.replace("__I18N_ES__", json.dumps(es, ensure_ascii=False))
t = ('<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
     '<meta name="viewport" content="width=device-width, initial-scale=1">\n' + t + "\n</html>\n")
(out / "index.html").write_text(t, encoding="utf-8")
print(f"wrote {out / 'index.html'}")
