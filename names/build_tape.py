"""Tape arcs, their extensions, anti-Tape arcs and their extensions (Parry orientation), and the flip arcs of all four.
Reader options: "arc" after Tape/anti-Tape, and "ext" or "extension"."""
import re, sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS, HIER

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/"

SIDE = ["upper supralat", "lower supralat", "upper infralat", "lower infralat"]
FAM = {"T": ("Tape", False, "Tape arcs"), "E": ("Tape", True, "Tape arc extensions"),
       "N": ("anti-Tape", False, "anti-Tape arcs"), "X": ("anti-Tape", True, "anti-Tape arc extensions")}
# non-flip raypaths by family and position (upper supralat, lower supralat, upper infralat, lower infralat)
RP = {"T": ["41", "51", "14", "15"], "E": ["412", "512", "124", "125"], "N": ["5182", "4172", "1247", "1258"], "X": ["582", "472", "147", "158"]}
# flip raypaths: Tape arcs and extensions split into apostrophe pairs (' , ''); anti-Tape arcs and extensions have three raypaths
FRP = {"T": [("461", "431"), ("531", "561"), ("165", "135"), ("134", "164")],
       "E": [("4162", "4132"), ("5132", "5162"), ("1265", "1235"), ("1234", "1264")],
       "N": [("51782", "51862", "51372"), ("41872", "41732", "41682"), ("12374", "12784", "12468"), ("12685", "12875", "12537")],
       "X": [("5782", "5862", "5372"), ("4872", "4732", "4682"), ("1374", "1784", "1468"), ("1685", "1875", "1537")]}
OBS = {"41": "x", "51": "x", "14": "x", "15": "x"}
FOBS = {"531": "p", "135": "?"}
LOG = {"41": "UST", "51": "LST", "14": "UIT", "15": "LIT"}
FLOG = {"531": "FLST", "135": "FUIT"}

# ---- checks behind the tables
MIRT = str.maketrans("364587", "635478")
EQ = [str.maketrans("4857", "8475"), str.maketrans("12", "21"), str.maketrans("485712", "847521")]
def cls(rp): return min([rp] + [rp.translate(t) for t in EQ])
def mir(rp): return rp.translate(MIRT)
for f in RP:
    for a, b in ((0, 1), (2, 3)):
        assert cls(mir(RP[f][a])) == cls(RP[f][b]), (f, a)
        assert sorted(cls(mir(x)) for x in FRP[f][a]) == sorted(cls(x) for x in FRP[f][b]), (f, a)
for f in "TE":                                     # apostrophe rule: ' = horizontal face on the other side from the parent's inclined face
    for pos, (p1, p2) in enumerate(FRP[f]):
        incl = next(ch for ch in RP[f][pos] if ch in "4578")
        other = "6" if incl in "48" else "3"
        assert other in p1 and other not in p2, (f, pos, p1, p2)

def face(rp):
    """the face group: the first inclined face the light meets (upper = 4 or 8, lower = 5 or 7)"""
    return "upper" if next(ch for ch in rp if ch in "4578") in "48" else "lower"
GROUP = {f: [face(rp) for rp in RP[f]] for f in RP}
# Marko's original letters follow the face groups (anti-Tape A1 = 4172, A2 = 5182; infralat anti-Tape B1 = 1247)
assert GROUP["N"] == ["lower", "upper", "upper", "lower"] and GROUP["X"] == ["lower", "upper", "upper", "lower"]
assert GROUP["T"] == GROUP["E"] == ["upper", "lower", "upper", "lower"]

def names(s, f, pos, ap=""):
    """name template; {A} = arc option, {X} = ext/extension, {SU}/{IN} = supralat/infralat or the full words; ap = flip apostrophe"""
    base, ext, _ = FAM[f]
    X = " {X}" if ext else ""
    lat = "{SU}" if pos < 2 else "{IN}"
    up = GROUP[f][pos] == "upper"
    side = SIDE[pos].split()[0]
    if s == "Descriptive": return f"{side} {lat} {base}{{A}}{X}{ap}"
    if s == "Alphas & nums": return f"{base}{{A}} {'A' if pos < 2 else 'B'}{'1' if up else '2'}{X}{ap}"
    if s == "Supralat-infralat AB": return f"{lat} {base}{{A}} {'A' if up else 'B'}{X}{ap}"
    if s == "Successive letter MIR pairs": return f"{base}{{A}} {'AB'[not up] if pos < 2 else 'CD'[not up]}{X}{ap}"
    if s == "Face group words": return f"{GROUP[f][pos]}-face {lat} {base}{{A}}{X}{ap}"
    if s == "Face group label": return f"{lat} {base}{{A}}{X}{ap} ({GROUP[f][pos]}-face)"
SCHEMES = ["Descriptive", "Alphas & nums", "Supralat-infralat AB", "Successive letter MIR pairs", "Face group words", "Face group label", "Orientation-raypath"]
HDR = {"Descriptive": "Tape - upper-lower,supralat-infralat,anti (descriptive)", "Alphas & nums": "Tape - AB,12 by face group (alphas & num)",
       "Supralat-infralat AB": "Tape - supralat-infralat,AB by face group", "Successive letter MIR pairs": "Tape - ABCD by face group (successive letter MIR pairs)",
       "Face group words": "Tape - upper-face/lower-face,supralat-infralat (face group words)", "Face group label": "Tape - supralat-infralat,(upper-face/lower-face) (face group label)",
       "Orientation-raypath": "Tape - orientation,raypath"}
ARC = [("Tape", ""), ("Tape arc", " arc")]
EXTW = [("ext", "ext"), ("extension", "extension")]
LATW = [("supralat", "supralat", "infralat"), ("supralateral", "supralateral", "infralateral")]
def render(t, a, e, l=0): return t.replace("{A}", ARC[a][1]).replace("{X}", EXTW[e][1]).replace("{SU}", LATW[l][1]).replace("{IN}", LATW[l][2])

LOOP = ("Each full loop is a Tape arc with its extension and an anti-Tape arc with its extension: simple. The anti-Tape arcs are named by their looks, hook-shaped like the Tape arcs, with their extensions as the straight arcs that join the hooks.",
        "The anti-Tape pair breaks the rule that the shorter raypath is the main arc and the longer one its extension (4172 is the arc, 472 its extension). Flip arcs do not always follow the shorter-longer rule either: no naming works without exceptions.")
GROUPS_NOTE = ("The four arcs of a face group share one light elevation range and appear and disappear together: for the supralat arcs, 41, 412, 4172 and 472 all have +33…−27. "
               "The face group is set by the first inclined face the light meets: an upper face (4 or 8) or a lower one (5 or 7); for the supralat arcs this is the entry face, for the infralat arcs the first face after the basal entry.")
TEXT = {
 "Descriptive": ("Upper or lower, supralat or infralat, Tape or anti-Tape, and \"ext\" for the extensions: upper supralat Tape, upper supralat anti-Tape ext. " + LOOP[0],
   "Familiar sky words, and the anti-Tape names follow what the arcs look like.",
   "Long names. " + LOOP[1] + " The sky words cut across the face groups: the upper supralat anti-Tape arc (5182) belongs with the lower supralat Tape arc.",
   "Holds in flip as inherited names: the sky words name the parent, not where the flip arc lies."),
 "Alphas & nums": ("A for the supralat arcs and B for the infralat ones; the number marks the face group, 1 for the upper-face group and 2 for the lower-face group. " + GROUPS_NOTE + " So Tape A1, Tape A1 ext, anti-Tape A1 and anti-Tape A1 ext appear together.",
   "Arcs that appear together share their letter and number. For the Tape arcs and the infralat anti-Tape arcs, 1 is also the upper arc, as in the other tables.",
   "For the supralat anti-Tape arcs, 1 is the lower arc (anti-Tape A1 = 4172), unlike in the other tables.",
   "Holds in flip: MIR partners keep their letter and apostrophe; the number names the parent's face group."),
 "Supralat-infralat AB": ("Supralat or infralat in words, A for the upper-face group and B for the lower-face group: supralat Tape A (41) appears with supralat anti-Tape A (4172). " + GROUPS_NOTE,
   "Keeps the familiar supralat and infralat, and arcs that appear together share their letter.",
   "A and B mark face groups here, while in the successive letter schemes they mark MIR pairs; for the supralat anti-Tape arcs, A is the lower arc.",
   "Holds in flip: MIR partners keep supralat or infralat and the apostrophe; A and B name the parent's face group."),
 "Successive letter MIR pairs": ("Successive letters for the MIR pairs, in table order, the upper-face group first: A and B are the supralat Tape arcs, C and D the infralat ones. The anti-Tape arcs and the extensions take the letter of their face group: anti-Tape A is 4172, which appears with Tape A.",
   "Matches the successive letter MIR pairs of the other tables, and arcs that appear together share their letter.",
   "Letters that mean nothing by themselves; for the supralat anti-Tape arcs, A is the lower arc.",
   "Holds in flip: MIR partners keep successive letters and the same apostrophe."),
 "Face group words": ("Upper-face or lower-face in place of upper or lower: upper-face supralat Tape (41), upper-face supralat Tape ext (412), upper-face supralat anti-Tape (4172), upper-face supralat anti-Tape ext (472). " + GROUPS_NOTE,
   "Says in words which arcs appear together, with no letters to learn, and works whichever numbering the faces have (4 or 8, 5 or 7).",
   "Long, and \"upper-face\" is easily read as the upper arc in the sky: the upper-face supralat anti-Tape arc is the lower one.",
   "Holds in flip as inherited names, but the face word names the parent's group: in the flip infralat arcs the horizontal reflection sends the light to the other inclined face first."),
 "Face group label": ("As the supralat-infralat AB scheme with the letters spelled out, the face group in parentheses at the end: supralat Tape (upper-face), supralat anti-Tape ext (upper-face). " + GROUPS_NOTE,
   "Spells out what the letters of the AB scheme mean, and keeps the name itself short.",
   "Long with the label, and close to the face group words scheme, differing mainly in word order.",
   "Holds in flip as inherited names; in the flip arcs the apostrophe goes before the label: flip supralat Tape' (upper-face). The face word names the parent's group."),
 "Orientation-raypath": ("The orientation code and the raypath: Par 41. The extensions and anti-Tape arcs show their extra reflections in the raypath (Par 412, Par 4172).",
   "Exact, and the faces in the raypath show the face group.",
   "A code rather than a name, and the pairing by looks (anti-Tape with Tape) is not visible.",
   "Holds in flip, with one caveat: the flip anti-Tape arcs and their extensions have three raypaths and none of them draws the whole arc, so all three are given (Par 51782,51862,51372)."),
}
FLEAD = ("As in the non-flip scheme, with \"flip\" before the whole name. The Tape arcs and their extensions split into apostrophe pairs, the apostrophe at the end of the name (before a label in parentheses): ' when the light reflects off the horizontal face "
         "on the other side from the parent's inclined face, '' off the same side ({c0}, {r0}; {c1}, {r1}). The anti-Tape arcs and their extensions have three raypaths each, with reflections off inclined faces, so they are not split.")
FT = {
 "Descriptive": ("Each flip name points straight to its parent.", "The sky words name the parent, not where the flip arc lies: a flip arc is its parent mirrored through the horizon."),
 "Alphas & nums": ("MIR partners keep their letter and apostrophe ({c0}, {c2}).", "The number names the parent's face group."),
 "Supralat-infralat AB": ("MIR partners keep supralat or infralat and the apostrophe ({c0}, {c2}).", "A and B name the parent's face group."),
 "Successive letter MIR pairs": ("MIR partners keep successive letters and the same apostrophe ({c0}, {c2}).", "Letters and apostrophes to learn."),
 "Face group words": ("Each flip name points straight to its parent and its face group.", "The face word names the parent's group: in the flip infralat arcs the horizontal reflection sends the light to the other inclined face first (165 meets face 5)."),
 "Face group label": ("Each flip name points straight to its parent and its face group.", "The apostrophe stands before the label ({c0}); the face word names the parent's group, as in the face group words scheme."),
 "Orientation-raypath": ("Names every flip arc exactly, apostrophe pairs included, with no extra marks.", "The flip anti-Tape arcs and their extensions have three raypaths and no generalist, so all three are given: {cN}."),
}
OPTS = [
 ("\"arc\"", [("Tape", "Upper supralat Tape, anti-Tape A1: \"arc\" left out, as observers usually do.", "Short.", "Doesn't say what kind of halo it is."),
              ("Tape arc", "\"arc\" right after Tape and anti-Tape: upper supralat Tape arc, anti-Tape arc A1 ext.", "Says what kind of halo it is, like \"zenith arc\".", "Longer, for a word observers take for granted.")]),
 ("Extension word", [("ext", "The short form: upper supralat Tape ext.", "Keeps long names shorter.", "An abbreviation rather than a word."),
                     ("extension", "The full word: upper supralat Tape extension.", "A proper word, easier for newcomers.", "Makes the longest names longer still.")]),
 ("Supralat / infralat", [("supralat, infralat", "The short forms, coined in the nomenclature article: upper supralat Tape.", "Short, and parallel to each other.", "Not yet used by anyone else, so readers may not recognise them."),
                          ("supralateral, infralateral", "The full words: upper supralateral Tape.", "Recognisable from the supralateral and infralateral arcs.", "Long, in names that are already long.")]),
]

def head(ws, hs):
    for c, h in enumerate(hs, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP

def build(flip):
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    tab = "Flip Tape arcs" if flip else "Tape arcs"
    ws = wb.create_sheet(tab); sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); pv = wb.create_sheet("Preview")
    hdrs = [("Flip " + HDR[s]) if flip else HDR[s] for s in SCHEMES]
    head(ws, ["code"] + hdrs + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code"] + (["Flip of", "Apostrophe"] if flip else []))
    rows = []                      # (code, family, pos, apostrophe, raypaths, parent code)
    code = 560 if flip else 540
    for fi, f in enumerate("TENX"):
        for pos in range(4):
            parent = 540 + fi * 4 + pos
            if not flip:
                rows.append((code, f, pos, "", [RP[f][pos]], None)); code += 1
            elif f in "TE":
                for ap, rp in zip(("'", "''"), FRP[f][pos]):
                    rows.append((code, f, pos, ap, [rp], parent)); code += 1
            else:
                rows.append((code, f, pos, "", list(FRP[f][pos]), parent)); code += 1
    for k, (cd, f, pos, ap, rps, parent) in enumerate(rows):
        r = k + 2
        ws.cell(r, 1, cd).font = N9
        for s, name in enumerate(SCHEMES):
            t = ("Par " + ",".join(rps)) if name == "Orientation-raypath" else ("flip " if flip else "") + names(name, f, pos, ap)
            ws.cell(r, 2 + s, t).font = N9
        ray = ",".join(rps)
        vals = [ray, (FOBS if flip else OBS).get(ray), "FLIP TAPE ARCS" if flip else "TAPE ARCS", ("flip " if flip else "") + FAM[f][2],
                "Parry orientation", "yes", None, (FLOG if flip else LOG).get(ray)] + ([parent, ap or None] if flip else [])
        for j, v in enumerate(vals):
            c = ws.cell(r, 2 + len(SCHEMES) + j, v); c.font = N9
            if j == 0: c.number_format = "@"
    for k, w in enumerate([7, 32, 24, 28, 24, 36, 36, 18, 11, 16, 24, 15, 6, 6, 8, 8, 10]):
        ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
    ws.freeze_panes = "B2"
    # schemes
    def cname(k, s):
        cd, f, pos, ap, rps, _ = rows[k]
        return ("Par " + ",".join(rps)) if SCHEMES[s] == "Orientation-raypath" else render(("flip " if flip else "") + names(SCHEMES[s], f, pos, ap), 0, 0)
    if not flip:
        head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
        for s, name in enumerate(SCHEMES):
            vals = [hdrs[s], "Tape arcs", None, None, name, *TEXT[name], ME]
            for j, v in enumerate(vals, 1):
                c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
        widths = (40, 12, 8, 8, 22, 70, 40, 45, 50, 16)
    else:
        nidx = next(k for k, row in enumerate(rows) if row[1] == "N")
        head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the non-flip scheme it inherits from)", "Title shown to readers", "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"])
        for s, name in enumerate(SCHEMES):
            def sub(t):
                t = t.replace("{cN}", cname(nidx, s))
                t = re.sub(r"\{r(\d+)\}", lambda m: ",".join(rows[int(m.group(1))][4]), t)
                return re.sub(r"\{c(\d+)\}", lambda m: cname(int(m.group(1)), s), t)
            idea = ("The orientation code and the flip raypath: Par 461, Par 431. Where an arc has three raypaths, all three are given." if name == "Orientation-raypath" else FLEAD)
            vals = [hdrs[s], "Flip Tape arcs", None, HDR[name], name, sub(idea), *[sub(x) for x in FT[name]], ME]
            for j, v in enumerate(vals, 1):
                c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
        widths = (44, 14, 8, 40, 22, 70, 40, 45, 16)
    for col, w in zip("ABCDEFGHIJ", widths): sc.column_dimensions[col].width = w
    # options
    head(op, ["Choice", "Option", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    r = 2
    for choice, opts in OPTS:
        for o in opts:
            for j, v in enumerate([choice, *o, ME], 1):
                c = op.cell(r, j, v); c.font = N9; c.alignment = WRAP
            r += 1
    for col, w in zip("ABCDEF", (16, 12, 60, 36, 36, 16)): op.column_dimensions[col].width = w
    # preview
    combos = [(s, a, e, l) for s in SCHEMES[:-1] for a in range(2) for e in range(2) for l in range(2)] + [(SCHEMES[-1], 0, 0, 0)]
    head(pv, ["code"] + [s + ("" if s == "Orientation-raypath" else f" · {ARC[a][0]} · {EXTW[e][0]} · {LATW[l][0]}") for s, a, e, l in combos])
    for k, row in enumerate(rows):
        pv.cell(k + 2, 1, row[0]).font = N9
        for j, (s, a, e, l) in enumerate(combos):
            pv.cell(k + 2, 2 + j, render(ws.cell(k + 2, 2 + SCHEMES.index(s)).value, a, e, l)).font = N9
    for c in range(1, len(combos) + 2):
        pv.column_dimensions[pv.cell(1, c).column_letter].width = 7 if c == 1 else 30
        for rr in range(1, len(rows) + 2): pv.cell(rr, c).fill = GREY
    pv.freeze_panes = "B2"
    lines = ["How this workbook is laid out",
             f"• One row per {'flip ' if flip else ''}Tape-group arc (codes {rows[0][0]}–{rows[-1][0]}, placeholders): Tape arcs, Tape arc extensions, anti-Tape arcs, anti-Tape arc extensions; in each, upper supralat, lower supralat, upper infralat, lower infralat.",
             "• Names are stored with slots filled from the reader's options (Options tab): {A} = \"arc\" after Tape or anti-Tape, or nothing; {X} = \"ext\" or \"extension\"; {SU} and {IN} = supralat and infralat, or the full words. Preview shows every combination, generated: look, don't edit.",
             "• Face groups: the letter schemes and the two face group schemes follow Marko's grouping by the first inclined face the light meets (upper face 4 or 8, lower face 5 or 7). The four arcs of a group share one light elevation range and appear together.",
             "• The anti-Tape arcs pair with the Tape arcs by looks, not by raypath: the anti-Tape arcs are hook-shaped like the Tape arcs, and their extensions are the straight arcs joining the hooks, as the Tape extensions do.",
             ("• Flip names: \"flip\" before the whole name and the apostrophe at the end. Tape arcs and extensions split into apostrophe pairs (' = reflection off the horizontal face on the other side from the parent's inclined face, '' = the same side). "
              "The anti-Tape arcs and extensions have three raypaths each, none drawing the whole arc, and are not split; Orientation-raypath gives all three.") if flip else "• Raypaths are written with the extension's basal reflection second (412, 5182); 472 and 582 exit through face 2, like their look-alikes 412 and 512.",
             *HIER, STATUS, "• The Raypath column is formatted as text."]
    for rr, t in enumerate(lines, 1): lg.cell(rr, 1, t).font = B9 if rr == 1 else N9
    lg.column_dimensions["A"].width = 140
    wb.save(OUT + ("halo_names_flip_tape_arcs.xlsx" if flip else "halo_names_tape_arcs.xlsx"))
    return rows

for fl in (False, True): build(fl)
print("built")
