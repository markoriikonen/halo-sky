"""
displays_build.py  -  halo displays for the Fingerprints viewer's Displays mode

Run:   python displays_build.py <displays folder> <forms.json> <images folder> <site folder> [<episodes.json>]

<displays folder>  one JSON file per display, as read from the Halo Display Log
<forms.json>       the halo forms list the Display Log uses ([code, name, group, subgroup, class, rare, mark])
<images folder>    the photos named in the documentation items (file names, or web-<id>-<n>.<ext>
                   for pictures given as web addresses, saved there by fetch_display_images.py)
<site folder>      the built viewer: writes data/displays.js and data/disp/*.jpg thumbnails
<episodes.json>    optional: the Log's episodes collection (displays/log/episodes.json), for halo episodes:
                   displays at several places that Marko judges to come from one weather situation

Prints the pictures it could not find.
"""
import sys, json, glob, os, re, hashlib, shutil, unicodedata
from pathlib import Path
from PIL import Image, ImageOps

ddir, forms_path, imgdir, site = map(Path, sys.argv[1:5])
THUMB = 420          # longest side, px

forms = {}
for c, n, g, s, cls, rare, mark in json.load(open(forms_path, encoding="utf-8")):
    forms.setdefault(c, [n, cls, rare, mark])

# country name -> ISO code, for the flags of national firsts (names and flags from the flag-icons package, MIT)
here = Path(__file__).resolve().parent
def norm(n):
    return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode().lower()).strip()
CC = {norm(c["name"]): c["code"] for c in json.load(open(here / "countries_iso.json", encoding="utf-8"))}
CC.update({"us": "us", "usa": "us", "united states": "us", "uk": "gb", "great britain": "gb", "england": "gb", "scotland": "gb",
           "wales": "gb", "czechia": "cz", "korea": "kr", "ivory coast": "ci", "the netherlands": "nl", "holland": "nl"})
out_flags = site / "data" / "flags"
out_flags.mkdir(parents=True, exist_ok=True)
for old in out_flags.glob("*.svg"):
    old.unlink()
shutil.copy(here / "flags" / "LICENSE-flag-icons.txt", out_flags / "LICENSE-flag-icons.txt")
no_cc = set()

out_img = site / "data" / "disp"
out_img.mkdir(parents=True, exist_ok=True)
for old in out_img.glob("*.jpg"):
    old.unlink()

def split_names(by):
    out = []
    for b in by:
        out += [x.strip() for x in re.split(r"[,;]", b) if x.strip()]
    return out

# Spanish notes (displays/notes_es.json): used only while the English they were made from still matches the Log's note
NOTES_ES = {k: v for k, v in json.load(open(here.parent / "displays" / "notes_es.json", encoding="utf-8")).items() if not k.startswith("_")} \
    if (here.parent / "displays" / "notes_es.json").exists() else {}
notes_untranslated = []
missing, displays = [], []
image_of = {}                     # (display id, thumbnail) -> the image file the Log names, for the episode photo
for f in sorted(ddir.glob("*.json"), key=lambda p: int(re.sub(r"\D", "", p.stem) or 0)):
    j = json.load(open(f, encoding="utf-8"))
    d = j.get("data", j)
    items = []
    for k, it in enumerate(d.get("items", []), 1):
        src = (it.get("image") or "").strip()
        thumb = ""; tw = th = 0
        if src:
            if src.lower().startswith("http"):
                cands = sorted(imgdir.glob(f"web-{d['id']}-{k}.*"))
            else:
                cands = [imgdir / src] if (imgdir / src).exists() else sorted(imgdir.glob(glob.escape(src) + ".*"))   # extension left out
            if cands:
                im = ImageOps.exif_transpose(Image.open(cands[0])); im.thumbnail((THUMB, THUMB))   # turned upright as the camera recorded it
                if im.mode not in ("RGB", "L"):
                    bg = Image.new("RGB", im.size, (255, 255, 255))
                    bg.paste(im, mask=im.convert("RGBA").split()[-1]); im = bg
                name = f"{d['id']}-{k}.jpg"
                im.convert("RGB").save(out_img / name, quality=82, optimize=True)
                thumb = name; tw, th = im.size      # the size goes with it, so the map pop-up knows its own size before the picture loads
                image_of[(str(d["id"]), name)] = src
            else:
                missing.append((d["id"], k, src))
        items.append({"type": it.get("type", "photo"), "by": split_names(it.get("by", [])), "link": it.get("link", ""),
                      "thumb": thumb, **({"tw": tw, "th": th} if thumb else {}), "perm": it.get("perm", ""), "shows": it.get("shows"), "card": it.get("card", True) is not False, "pop": bool(it.get("pop")), "sim": bool(it.get("sim"))})
    keep = ["id", "date", "enddate", "time", "place", "country", "lat", "lon", "light", "cloud", "halos", "doubtful", "novel", "nfc", "maxsim", "notes", "auto", "created", "episode"]
    rec = {k: d.get(k) for k in keep}
    # one kind of national first since 7 Dec 2026: a "possible" one left in a record counts as a national first
    rec["nfc"] = list(dict.fromkeys((d.get("nfc") or []) + (d.get("nfp") or [])))
    note = (d.get("notes") or "").strip()
    tr = NOTES_ES.get(str(d["id"]))
    if note and tr and tr.get("en", "").strip() == note: rec["notes_es"] = tr["es"]
    elif note: notes_untranslated.append(d["id"])
    # where the crystals were and what the light was, beyond sky/cloud and sun/moon/artificial (added 30 Nov 2026)
    rec["surface"] = d.get("surface") or []
    rec["onsurface"] = d.get("onsurface") or []                 # halos seen on the surface when a display has both
    rec["lightsub"] = d.get("lightsub") if d.get("lightsub") == "city" else ""   # artificial: "city" for city lights, otherwise nothing
    rec["body"] = (d.get("body") or "").strip() if d.get("light") == "planet" else ""
    # "More from this day": one link per line, the rest of the line is its label
    rec["more"] = []
    for line in str(d.get("more") or "").splitlines():
        m = re.search(r"https?://\S+", line)
        if m:
            label = (line[:m.start()] + line[m.end():]).strip(" \t-–—:|·")
            rec["more"].append({"url": m.group(0), "label": label})
    for n, link in enumerate(rec["more"], 1):         # Spanish label from displays/notes_es.json entry "<id>.more<n>", while its English still matches
        tr = NOTES_ES.get(f"{d['id']}.more{n}")
        if tr and tr.get("en", "").strip() == link["label"]: link["label_es"] = tr["es"]
        elif link["label"]: notes_untranslated.append(f"{d['id']}.more{n}")
    rec["items"] = items
    cc = CC.get(norm(d.get("country") or ""))
    rec["cc"] = cc
    if cc and (here / "flags" / f"{cc}.svg").exists():
        shutil.copy(here / "flags" / f"{cc}.svg", out_flags / f"{cc}.svg")
    elif d.get("country"):
        no_cc.add(d["country"])
    displays.append(rec)

# halo episodes: displays sharing an episode id; the episode's own record gives its name, reason and chosen photo
EP_META = {}
if len(sys.argv) > 5 and Path(sys.argv[5]).exists():
    raw = json.load(open(sys.argv[5], encoding="utf-8"))
    for e in (raw.get("records", []) if isinstance(raw, dict) else raw):
        EP_META[str(e.get("id"))] = e
episodes, by_ep = [], {}
for d in displays:
    if d.get("episode"): by_ep.setdefault(str(d["episode"]), []).append(d)
for eid, mem in sorted(by_ep.items(), key=lambda kv: int(re.sub(r"\D", "", kv[0]) or 0)):
    if len(mem) < 2:                                  # an episode needs at least two places
        for d in mem: d["episode"] = ""
        continue
    mem.sort(key=lambda d: (d.get("date") or "", d.get("time") or "", d.get("place") or ""))
    meta, photo = EP_META.get(eid, {}), None
    want = str(meta.get("photo") or "")
    if "|" in want:
        did, img = want.split("|", 1)
        for d in mem:
            for it in d["items"]:
                if str(d["id"]) == did and it["thumb"] and image_of.get((did, it["thumb"])) == img:
                    photo = {"id": d["id"], "thumb": it["thumb"], "by": it["by"], "sim": it["sim"]}
    if not photo:                                     # none chosen: the first place's map pop-up picture
        for d in mem:
            it = next((i for i in d["items"] if i["pop"] and i["thumb"]), None) or next((i for i in d["items"] if i["thumb"]), None)
            if it:
                photo = {"id": d["id"], "thumb": it["thumb"], "by": it["by"], "sim": it["sim"]}; break
    ep = {"id": eid, "name": (meta.get("name") or "").strip(), "reason": (meta.get("reason") or "").strip(), "members": [d["id"] for d in mem], "photo": photo}
    for k in ("name", "reason"):                      # Spanish, from displays/notes_es.json entries "E1.name", "E1.reason"
        tr = NOTES_ES.get(f"{eid}.{k}")
        if ep[k] and tr and tr.get("en", "").strip() == ep[k]: ep[k + "_es"] = tr["es"]
        elif ep[k]: notes_untranslated.append(f"{eid}.{k}")
    episodes.append(ep)
if episodes: print(f"  {len(episodes)} halo episode(s): " + "; ".join(f"{e['id']} = displays {', '.join(map(str, e['members']))}" for e in episodes))

# firsts: for each halo, one certain first per country (and one certain world first), and any uncertain ones before it;
# a first is also odd when an earlier display in the log already has that halo as certain
firsts_odd = []
def _name(c): return (forms.get(c) or [c])[0]
for kind, key, scope in (("national first", "nfc", lambda d: d.get("country") or "?"), ("world first", "novel", lambda d: "world")):
    groups = {}
    for d in displays:
        for c in d.get(key) or []: groups.setdefault((scope(d), c), []).append(d)
    for (where, c), ds in groups.items():
        sure = [d for d in ds if c not in (d.get("doubtful") or [])]
        if len(sure) > 1: firsts_odd.append(f"{_name(c)}: more than one certain {kind} ({where}): displays {', '.join(d['id'] for d in sure)}")
        if sure:
            later = [d for d in ds if d not in sure and (d.get("date") or "") > (sure[0].get("date") or "")]
            if later: firsts_odd.append(f"{_name(c)}: uncertain {kind} after the certain one ({where}): displays {', '.join(d['id'] for d in later)} after {sure[0]['id']}")
        for d in ds:
            earlier = [e for e in displays if e is not d and scope(e) == where and c in (e.get("halos") or []) and c not in (e.get("doubtful") or [])
                       and (e.get("date") or "") < (d.get("date") or "")]
            if earlier: firsts_odd.append(f"{_name(c)}: {kind} at display {d['id']}, but display {earlier[0]['id']} ({earlier[0].get('date')}) has it earlier ({where})")

used = sorted({c for d in displays for c in d["halos"]})
data = {"forms": {c: forms[c] for c in used if c in forms}, "unknown": [c for c in used if c not in forms], "displays": displays, "episodes": episodes}
(site / "data" / "displays.js").write_text("window.FP_DISPLAYS=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
print(f"{len(displays)} displays, {sum(1 for d in displays for i in d['items'] if i['thumb'])} thumbnails -> {site / 'data'}")
for m in missing:
    print(f"  missing picture: display {m[0]} item {m[1]}: {m[2]}")
for m in firsts_odd:
    print("  firsts:", m)
if notes_untranslated:
    print("  notes without a current Spanish translation (displays/notes_es.json):", ", ".join(map(str, notes_untranslated)))
if no_cc:
    print("  countries without a flag:", ", ".join(sorted(no_cc)))
if data["unknown"]:
    print("  halo codes not in the list:", ", ".join(data["unknown"]))
