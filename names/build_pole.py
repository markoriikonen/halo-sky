"""Pole arcs (zenith, nadir, upper and lower horizon arcs and their extensions) in Parry and plate orientation, and their flip arcs.
Names are stored once per scheme as templates with slots; the Parry/Tape wording and the extension name are reader options."""
import sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/"

# (orientation P = Parry / L = plate, kind, base word index 0-3, raypath, flip raypath)
KINDS = ["zenith", "nadir", "upper horizon", "lower horizon"]
LET, NUM = ["A", "B", "C", "D"], ["A1", "A2", "B1", "B2"]
HALOS = []
for o, arcs, exts, farcs, fexts in [("P", ["31", "61", "13", "16"], ["312", "612", "123", "126"], ["361", "631", "136", "163"], ["3162", "6132", "1236", "1263"]),
                                    ("L", ["13", "23", "31", "32"], ["135", "235", "351", "352"], ["123", "213", "312", "321"], ["1235", "2135", "3152", "3251"])]:
    for i in range(4): HALOS.append((o, "arc", i, arcs[i], farcs[i]))
    for i in range(4): HALOS.append((o, "ext", i, exts[i], fexts[i]))
# a plate extension has a second raypath, straight across the crystal; it stays named after the main one (Marko, 23 Dec 2026)
SECOND = {"135": "136", "235": "236", "351": "361", "352": "362", "1235": "1236", "2135": "2136", "3152": "3162", "3251": "3261"}
OBS = {("P", "312"): "?", ("L", "13"): "x", ("L", "23"): "x", ("L", "31"): "x", ("L", "32"): "x", ("L", "135"): "x"}   # keyed by orientation: raypaths repeat across the two
FOBS = {("P", "6132"): "?", ("L", "213"): "x", ("L", "312"): "p", ("L", "2135"): "x"}
LOG = {("L", "13"): "ZA", ("L", "23"): "NA", ("L", "31"): "UHA", ("L", "32"): "LHA", ("L", "135"): "ZDU"}
FLOG = {("L", "213"): "FNA", ("L", "312"): "FUHA", ("L", "2135"): "FNDU"}
RARE = {("L", "13"): "no", ("L", "32"): "no"}

def template(s, h):
    """the name template of halo h in scheme s; slots {O} orientation word before, {S} after; extensions: {E} zenith/nadir phrase, {H} horizon phrase, {K} and {X} the letter schemes' word and suffix"""
    o, kind, i, rp, _ = h
    code = "Par" if o == "P" else "pla"
    if s == "Orientation-raypath": return f"{code} {rp}"
    if s == "Descriptive":
        if kind == "arc": return f"{{O}}{KINDS[i]} arc{{S}}"
        return f"{{O}}{KINDS[i]} {{E}}{{S}}" if i < 2 else f"{{O}}{KINDS[i]} {{H}}{{S}}"
    tag = LET[i] if s == "Alphabets" else NUM[i]
    return f"{{O}}pole arc {tag}{{S}}" if kind == "arc" else f"{{O}}pole {{K}} {tag}{{X}}{{S}}"
def family_template(h, flip):
    return ("flip " if flip else "") + ("{F}pole arcs" if h[1] == "arc" else "{F}pole {P}")

SCHEMES = ["Descriptive", "Alphabets", "Alphas & nums", "Orientation-raypath"]
HDR = {"Descriptive": "Pole arcs - zenith-nadir-horizon (descriptive)", "Alphabets": "Pole arcs - ABCD (successive letter MIR pairs)",
       "Alphas & nums": "Pole arcs - AB,12 (alphas & num)", "Orientation-raypath": "Pole arcs - orientation,raypath"}

WORDING = [   # name, {orientation: (family word, word before the name, word after the name)}, idea, strengths, weaknesses
 ("Tape", {"P": ("Tape ", "Tape ", ""), "L": ("plate ", "plate ", "")},
  "The Parry-orientation pole arcs are named after Tape: family Tape pole arcs, arcs Tape zenith arc and so on. The plate arcs are plate zenith arc and so on.",
  "One word for family and arcs, and \"Parry\" stays with the Parry arcs proper.",
  "\"Tape\" is a person's name, not an orientation word like \"plate\", so the two orientations are named in different ways."),
 ("Parry", {"P": ("Parry ", "Parry ", ""), "L": ("plate ", "plate ", "")},
  "\"Parry\" as the orientation word: Parry pole arcs, Parry zenith arc, matching plate pole arcs, plate zenith arc.",
  "Matches the plate names word for word, and \"Parry\" already names the orientation.",
  "Parry's name spreads to yet more arcs, and \"Parry zenith arc\" can be read as a kind of Parry arc rather than a zenith arc from Parry-oriented crystals."),
 ("Parry family, Tape arcs", {"P": ("Parry ", "Tape ", ""), "L": ("plate ", "plate ", "")},
  "The family is named after the orientation (Parry pole arcs, matching plate pole arcs), the arcs after Tape (Tape zenith arc).",
  "The family heading matches the plate family, and the arcs keep a name of their own.",
  "Two different words for one set of arcs."),
 ("Orientation in parentheses", {"P": ("Parry ", "", " (Parry)"), "L": ("plate ", "", " (plate)")},
  "The orientation as a qualifier after the name: zenith arc (Parry), zenith arc (plate). The families are Parry pole arcs and plate pole arcs.",
  "The arc's own name comes first, and both orientations are treated alike.",
  "Longer, and the parentheses have to be kept whenever the name is quoted."),
]
HORIZON_NOTE = " The horizon arc extensions stay \"ext\" in every option: an observed one is named after its observer."
EXTOPT = [    # name, {orientation: extension phrase}, drop the orientation word on these arcs, idea, strengths, weaknesses ("ext" and "circle" serve every named scheme, the persons' names only the descriptive one)
 ("ext", {"P": "arc ext", "L": "arc ext"}, False,
  "The neutral \"extension\": zenith arc ext, nadir arc ext." + HORIZON_NOTE,
  "No person's name.", "\"ext\" is an abbreviation rather than a name."),
 ("circle", {"P": "circle", "L": "circle"}, False,
  "The extension is what completes the arc towards a circle around the pole of the sky, so it is called the circle: zenith circle, nadir circle, upper and lower horizon circle, and in the letter schemes pole circle A. The family is pole circles. From Marko's table of pole arcs and pole circles (Dec 2026).",
  "Names zenith, nadir and horizon extensions alike, with no leftover \"ext\" and no person's name, and carries on to the multiple-scattering circles.",
  "In Parry orientation the word promises too much: raypath 312 covers only the side away from the light source, about 170–245° of azimuth by a direction-only trace. In plate orientation it is true: 135 and 136 together go all the way round, and so do 352 and 362. With the Tape wording it also stretches Tape's name to a circle, which Marko's table doubts."),
 ("Kern", {"P": "Kern arc", "L": "Kern arc"}, False,
  "The traditional name: zenith Kern arc, nadir Kern arc, in both orientations." + HORIZON_NOTE,
  "The name observers already use.", "Kern's claim is disputed: the nomenclature article argues that Dufay has the better one."),
 ("Dufay", {"P": "Dufay arc", "L": "Dufay arc"}, False,
  "Named after Dufay: zenith Dufay arc, nadir Dufay arc, in both orientations." + HORIZON_NOTE,
  "Gives the name to the observer with the better claim, as argued in the nomenclature article.", "Unfamiliar to most observers."),
 ("Barwick", {"P": "Barwick arc", "L": "Barwick arc"}, False,
  "Named after Barwick (Denver 1876): zenith Barwick arc, nadir Barwick arc, in both orientations and in multiple scattering." + HORIZON_NOTE,
  "Barwick's is the most reliable observation of the feature until Saskatoon 1970.", "Neither the first observation (Dufay's) nor the traditional name (Kern's, the fourth known observation). What Barwick saw was the multiple-scattering circle, which the name then no longer singles out."),
 ("Dufay, Kern, Barwick", {"P": "Kern arc", "L": "Dufay arc"}, True,
  "One person for each: Dufay for the plate extensions, Kern for the Parry ones, Barwick for multiple scattering (in the multiple-scattering workbook). The person's name tells the orientation, so these arcs carry no orientation word: zenith Dufay arc, zenith Kern arc. Where there is multiple scattering, the single-crystal arc is there too, and the two together can be called Dufay-Barwick." + HORIZON_NOTE,
  "Each person keeps an arc, and the names stay short and can be joined: Dufay-Barwick. Dufay is already in use among Chinese observers.", "Readers have to learn which name goes with which orientation."),
]

CIRC = [k for k, x in enumerate(EXTOPT) if x[0] == "circle"][0]
LETTER_EXT = [0, CIRC]     # the extension options the letter schemes can use

def render(t, h, w, e):
    o, kind, i = h[0], h[1], h[2]
    F, O, S = WORDING[w][1][o]
    E = EXTOPT[e][1][o]
    if kind == "ext" and i < 2 and "{E}" in t and EXTOPT[e][2]:
        O, S = "", ""
    H, K, X, P = ("circle", "circle", "", "circles") if e == CIRC else ("arc ext", "arc", " ext", "arc extensions")
    for slot, v in (("F", F), ("O", O), ("S", S), ("E", E), ("H", H), ("K", K), ("X", X), ("P", P)): t = t.replace("{" + slot + "}", v)
    return t

TEXT = {
 "Descriptive": ("The traditional words: zenith and nadir arc, upper and lower horizon arc, extensions after them. The orientation word and the name of the zenith and nadir arc extensions are chosen separately (Options tabs).",
   "Familiar words that say where each arc lies.", "Longer than the letter schemes.",
   "Holds in flip as an inherited name: the words name the parent arc, not where the flip arc lies (a flip arc is its parent mirrored through the horizon: the flip zenith arc lies below the horizon)."),
 "Alphabets": ("No sky words: the two arcs of each MIR pair get successive letters, the upper arc first: A and B are the zenith and nadir arcs, C and D the upper and lower horizon arcs; an extension is pole arc A ext or pole circle A (Option - extension name). The orientation word is chosen separately.",
   "Short, and the MIR pairs show in the letters, as in the Parry and odd radius tables.", "Letters that mean nothing by themselves.",
   "Holds in flip: MIR partners keep successive letters."),
 "Alphas & nums": ("A letter for each MIR pair and a number for its two arcs: A1 and A2 are the zenith and nadir arcs, B1 and B2 the upper and lower horizon arcs; 1 is the upper arc, as in the Parry and odd radius tables. An extension is pole arc A1 ext or pole circle A1 (Option - extension name). The orientation word is chosen separately.",
   "Compact and regular, matching the other tables.", "Letters and numbers to learn.",
   "Holds in flip: MIR partners keep their letter; the number names the parent's side."),
 "Orientation-raypath": ("The orientation code and the raypath: Par 31 for the zenith arc in Parry orientation, pla 13 in plate orientation.",
   "Needs none of the wording or extension choices, and tells the two orientations apart by itself.", "A code rather than a name.",
   "Holds fully in flip: Par 361, pla 123."),
}
FTEXT = {
 "Descriptive": ("Each flip name points straight to its parent.", "The words name the parent, not where the flip arc lies: a flip arc is its parent mirrored through the horizon."),
 "Alphabets": ("MIR partners keep successive letters (flip pole arc A and B).", "Letters to learn."),
 "Alphas & nums": ("MIR partners keep their letter (flip pole arc A1 and A2).", "The number names the parent's side, not where the flip arc lies."),
 "Orientation-raypath": ("Works fully in flip: the flip raypath names the arc.", "Still a code rather than a name."),
}

def head(ws, hs):
    for c, h in enumerate(hs, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP

def build(flip):
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    tab = "Flip pole arcs" if flip else "Pole arcs"
    ws = wb.create_sheet(tab); sc = wb.create_sheet("Schemes")
    ow = wb.create_sheet("Option - wording"); oe = wb.create_sheet("Option - extension name"); pv = wb.create_sheet("Preview")
    hdrs = [("Flip " + HDR[s][0].lower() + HDR[s][1:]) if flip else HDR[s] for s in SCHEMES]
    head(ws, ["code"] + hdrs + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code"] + (["Flip of"] if flip else []))
    for k, h in enumerate(HALOS):
        r = k + 2; o, kind, i, rp, frp = h
        code = (520 if flip else 500) + k
        ws.cell(r, 1, code).font = N9
        for s, name in enumerate(SCHEMES):
            t = template(name, h)
            if flip: t = template(name, (o, kind, i, frp, frp)) if name == "Orientation-raypath" else "flip " + t
            ws.cell(r, 2 + s, t).font = N9
        ray = frp if flip else rp
        vals = [ray + "," + SECOND[ray] if (o, kind) == ("L", "ext") else ray, (FOBS if flip else OBS).get((o, ray)), "FLIP POLE ARCS" if flip else "POLE ARCS", family_template(h, flip),
                "Parry orientation" if o == "P" else "Plate orientation, basic crystals",
                "yes" if flip else RARE.get((o, rp), "yes"), None, (FLOG if flip else LOG).get((o, ray))] + ([500 + k] if flip else [])
        for j, v in enumerate(vals):
            cell = ws.cell(r, 2 + len(SCHEMES) + j, v); cell.font = N9
            if j == 0: cell.number_format = "@"
    for k, w in enumerate([7, 30, 24, 24, 16, 9, 11, 13, 26, 26, 6, 6, 9, 8]):
        ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
    ws.freeze_panes = "B2"
    # schemes
    if not flip:
        head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
        for s, name in enumerate(SCHEMES):
            vals = [hdrs[s], "Pole arcs", None, None, name, *TEXT[name], ME]
            for j, v in enumerate(vals, 1):
                c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
        widths = (40, 12, 8, 8, 20, 70, 40, 34, 50, 16)
    else:
        head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the non-flip scheme it inherits from)", "Title shown to readers", "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"])
        for s, name in enumerate(SCHEMES):
            idea = ("The orientation code and the flip raypath: Par 361, pla 123." if name == "Orientation-raypath"
                    else "As in the non-flip scheme, with \"flip\" before the whole name, the orientation word included: flip Parry zenith arc, flip zenith arc (plate). The pole arcs and their extensions have one raypath each, so there are no apostrophe pairs.")
            vals = [hdrs[s], "Flip pole arcs", None, HDR[name], name, idea, *FTEXT[name], ME]
            for j, v in enumerate(vals, 1):
                c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
        widths = (44, 14, 8, 40, 20, 70, 40, 40, 16)
    for col, w in zip("ABCDEFGHIJ", widths): sc.column_dimensions[col].width = w
    # options
    head(ow, ["Option", "Parry: family word", "Parry: word before the name", "Parry: word after the name", "plate: family word", "plate: word before the name", "plate: word after the name", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    for k, (n, d, idea, good, bad) in enumerate(WORDING, start=2):
        vals = [n, *[x.strip() or "—" for x in d["P"]], *[x.strip() or "—" for x in d["L"]], idea, good, bad, ME]
        for j, v in enumerate(vals, 1):
            c = ow.cell(k, j, v); c.font = N9; c.alignment = WRAP
    for col, w in zip("ABCDEFGHIJK", (24, 12, 12, 12, 12, 12, 12, 60, 40, 40, 16)): ow.column_dimensions[col].width = w
    head(oe, ["Option", "Parry: zenith and nadir arc extensions", "plate: zenith and nadir arc extensions", "Horizon arc extensions", "Letter schemes", "Orientation word on these arcs", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    for k, (n, d, drop, idea, good, bad) in enumerate(EXTOPT, start=2):
        vals = [n, d["P"], d["L"], "circle" if k - 2 == CIRC else "arc ext", {0: "pole arc A ext", CIRC: "pole circle A"}.get(k - 2, "— (as ext)"), "none" if drop else "as chosen", idea, good, bad, ME]
        for j, v in enumerate(vals, 1):
            c = oe.cell(k, j, v); c.font = N9; c.alignment = WRAP
    for col, w in zip("ABCDEFGHIJ", (26, 16, 16, 12, 16, 12, 70, 40, 50, 16)): oe.column_dimensions[col].width = w
    # preview: every combination, generated
    combos = [("Descriptive", w, e) for w in range(4) for e in range(len(EXTOPT))] + [(s, w, e) for s in ("Alphabets", "Alphas & nums") for w in range(4) for e in LETTER_EXT] + [("Orientation-raypath", None, None)]
    head(pv, ["code"] + [f"{s}" + (f" · {WORDING[w][0]}" if w is not None else "") + (f" · {EXTOPT[e][0]}" if e is not None else "") for s, w, e in combos])
    for k, h in enumerate(HALOS):
        r = k + 2
        pv.cell(r, 1, (520 if flip else 500) + k).font = N9
        for j, (s, w, e) in enumerate(combos):
            t = ws.cell(r, 2 + SCHEMES.index(s)).value
            pv.cell(r, 2 + j, render(t, h, w or 0, e or 0)).font = N9
    fr = len(HALOS) + 3
    pv.cell(fr, 1, "Family headings").font = B9
    for k, h in enumerate(HALOS):
        pv.cell(fr + 1 + k, 1, (520 if flip else 500) + k).font = N9
        for j, (w, e) in enumerate([(w, e) for w in range(4) for e in LETTER_EXT]):
            if k == 0: pv.cell(fr, 2 + j, WORDING[w][0] + (" · circle" if e == CIRC else "")).font = B9
            pv.cell(fr + 1 + k, 2 + j, render(family_template(h, flip), h, w, e)).font = N9
    for c in range(1, len(combos) + 2):
        pv.column_dimensions[pv.cell(1, c).column_letter].width = 7 if c == 1 else 26
        for r in range(1, len(HALOS) + 2): pv.cell(r, c).fill = GREY
    pv.freeze_panes = "B2"
    lines = ["How this workbook is laid out",
             f"• One row per {'flip ' if flip else ''}pole arc, Parry and plate orientation together (codes {520 if flip else 500}–{(520 if flip else 500) + 15}, placeholders). Parry orientation first, then plate; arcs, then their extensions.",
             "• The names are stored once per scheme as templates with slots, filled from the reader's options: {O} = the orientation word before the name, {S} = after it, {F} = the family word. On the extensions: {E} = the zenith and nadir phrase, {H} = the horizon phrase, {K} and {X} = the word and suffix in the letter schemes, {P} = the family's last words. See the two Option tabs.",
             "• The reader chooses a scheme, a wording for the Parry-orientation arcs, and the extension name. \"ext\" and \"circle\" work in every named scheme; persons' names only in the descriptive one. The multiple-scattering pole circles (halo_names_ms_pole_circles.xlsx) follow the same choices.",
             "• Preview shows every combination and the family headings, generated from the templates: look, don't edit; changes go into the group tab or the Option tabs.",
             "• \"flip\" leads the whole name, the orientation word included (flip Parry zenith arc), as in the other tables." if flip else "• Hierarchy as in the other workbooks: Orientation class → Family → halos. These options are meant to be site-wide wherever the same choice recurs (the Parry/Tape wording will come back with other 90° arcs).",
             STATUS, "• The Raypath column is formatted as text."]
    for r, t in enumerate(lines, 1): lg.cell(r, 1, t).font = B9 if r == 1 else N9
    lg.column_dimensions["A"].width = 140
    wb.save(OUT + ("halo_names_flip_pole_arcs.xlsx" if flip else "halo_names_pole_arcs.xlsx"))

if __name__ == "__main__":
    for f in (False, True): build(f)
    print("built")
