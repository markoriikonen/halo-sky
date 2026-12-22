"""Ounasvaara arcs (supralat and infralat, Parry orientation), their extensions, and the flip arcs of both.
Reader options: "arc", ext/extension, supralat/supralateral, side/lateral. Xxxxxx = place-name slot for the first observed infralat arc."""
import re, sys
sys.path.insert(0, "/home/claude/names")
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS, HIER
from ounas_check import is_flip, G, SYM

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/"

# ---- Marko's table (Ounasvaara_arcs_for_Claude.xlsx); order: supralat A1 A2 B1 B2, infralat A1 A2 B1 B2
MAIN = ["351", "641", "481", "571", "146", "153", "148", "157"]          # alternate prism face raypaths
ADJ = ["381", "671", "451", "541", "176", "183", "178", "187"]           # adjacent prism face raypaths (negligible)
EXT_M = ["3152", "6142", "4182", "5172", "1246", "1253", "1248", "1257"]
EXT_A = ["3182", "6172", "4152", "5142", "1276", "1283", "1278", "1287"]
FLIP = ["3761,3681,3571", "6831,6371,6481", "4671,4751,4861", "5381,5841,5731",
        "1463,1653,1573", "1536,1346,1486", "1485,1835,1375", "1574,1764,1684"]   # 1468 in the table corrected to 1486
FLIP_EXT_SHORT = ["31762,682,572", "61832,372,482", "41672,752,862", "51382,842,732",
                  "12463,653,573", "12536,346,486", "12485,835,375", "12574,764,684"]
OBS = {"481": "x", "4182": "x"}
LOG = {"481": "SOC", "4182": "SOCX"}

def ext(rp): return rp[0] + "1" + rp[1:-1] + "2" if rp[-1] == "1" else "12" + rp[1:]   # basal reflection written second
def unshort(s):
    a = s.split(","); return [a[0]] + [a[0][:2] + x for x in a[1:]]
FLIP_EXT = [ext_list for ext_list in ([ext(r) for r in f.split(",")] for f in FLIP)]

# ---- checks
MIRT = str.maketrans("364587", "635478")
EQ = [str.maketrans("4857", "8475"), str.maketrans("12", "21"), str.maketrans("485712", "847521")]
def cls(rp): return min([rp] + [rp.translate(t) for t in EQ])
def mir(rp): return rp.translate(MIRT)
for i in range(0, 8, 2):
    assert cls(mir(MAIN[i])) == cls(MAIN[i + 1]) and cls(mir(ADJ[i])) == cls(ADJ[i + 1])
    assert sorted(cls(mir(x)) for x in FLIP[i].split(",")) == sorted(cls(x) for x in FLIP[i + 1].split(","))
for i in range(8):
    assert ext(MAIN[i]) == EXT_M[i] and ext(ADJ[i]) == EXT_A[i]
    assert FLIP_EXT[i] == unshort(FLIP_EXT_SHORT[i]), (i, FLIP_EXT[i])
    for f, fe in zip(FLIP[i].split(","), FLIP_EXT[i]):
        assert is_flip(MAIN[i], f) and is_flip(EXT_M[i], fe), (MAIN[i], f)
    # adjacent raypath: same direction map as the alternate one
    assert any(np.allclose(G(ADJ[i]), S @ G(MAIN[i]) @ S) for S, _ in SYM.values())
for i in range(4):                               # infralat = supralat reversed
    assert cls(MAIN[i][::-1]) == cls(MAIN[4 + [1, 0, 2, 3][i]])
def firstprism(rp): return next(ch for ch in rp if ch in "345678")
assert [firstprism(r) in "348" for r in MAIN] == [True, False] * 4       # 1 = light meets a face of the upper half first

# ---- rows: (lat 0/1, type 0=A/1=B, num 0/1, ext)
ARCS = [(lat, typ, num, e) for e in (False, True) for lat in (0, 1) for typ in (0, 1) for num in (0, 1)]
def idx(lat, typ, num): return lat * 4 + typ * 2 + num
SKY = {(0, 0, 0): "upper {S}", (0, 0, 1): "lower {S}", (0, 1, 0): "zenith", (0, 1, 1): "nadir",
       (1, 0, 0): "lower {S}", (1, 0, 1): "upper {S}", (1, 1, 0): "upper horizon", (1, 1, 1): "lower horizon"}

def tnum(lat, typ, num):
    """number by the Tape face rule: 1 if the first inclined face the light meets is an upper one (4 or 8)"""
    return 0 if next(ch for ch in MAIN[idx(lat, typ, num)] if ch in "4578") in "48" else 1
assert [tnum(*a[:3]) for a in ARCS[:8]] == [1, 0, 0, 1, 0, 1, 0, 1]      # only the supralat side arcs swap
TR = ", Tape face rule"
def names(s, lat, typ, num, e):
    X = " {X}" if e else ""
    LAT = "{SU}" if lat == 0 else "{IN}"
    LOC = "Ounasvaara{A}" if lat == 0 else "Xxxxxx{A}"
    nt = tnum(lat, typ, num)
    an, ant = f"{'AB'[typ]}{num + 1}", f"{'AB'[typ]}{nt + 1}"
    abcd, abcdt = "ABCD"[typ * 2 + num], "ABCD"[typ * 2 + nt]
    sky = SKY[(lat, typ, num)]
    return {"Alphas & nums": f"{LAT} Ounasvaara{{A}} {an}{X}",
            "Alphas & nums" + TR: f"{LAT} Ounasvaara{{A}} {ant}{X}",
            "Successive letter MIR pairs": f"{LAT} Ounasvaara{{A}} {abcd}{X}",
            "Successive letter MIR pairs" + TR: f"{LAT} Ounasvaara{{A}} {abcdt}{X}",
            "Descriptive": f"{sky} {LAT} Ounasvaara{{A}}{X}",
            "Place names, alphas & nums": f"{LOC} {an}{X}",
            "Place names, alphas & nums" + TR: f"{LOC} {ant}{X}",
            "Place names, successive letters": f"{LOC} {abcd}{X}",
            "Place names, successive letters" + TR: f"{LOC} {abcdt}{X}",
            "Place names, descriptive": f"{sky} {LOC}{X}"}[s]
SCHEMES = ["Alphas & nums", "Alphas & nums" + TR, "Successive letter MIR pairs", "Successive letter MIR pairs" + TR, "Descriptive",
           "Place names, alphas & nums", "Place names, alphas & nums" + TR, "Place names, successive letters", "Place names, successive letters" + TR,
           "Place names, descriptive", "Orientation-raypath"]
HDR = {"Alphas & nums": "Ounasvaara - supralat-infralat,AB,12 (alphas & num)",
       "Alphas & nums" + TR: "Ounasvaara - supralat-infralat,AB,12 by Tape face rule (alphas & num)",
       "Successive letter MIR pairs": "Ounasvaara - supralat-infralat,ABCD (successive letter MIR pairs)",
       "Successive letter MIR pairs" + TR: "Ounasvaara - supralat-infralat,ABCD by Tape face rule (successive letter MIR pairs)",
       "Descriptive": "Ounasvaara - side-zenith-horizon,supralat-infralat (descriptive)",
       "Place names, alphas & nums": "Ounasvaara & Xxxxxx - AB,12 (alphas & num)",
       "Place names, alphas & nums" + TR: "Ounasvaara & Xxxxxx - AB,12 by Tape face rule (alphas & num)",
       "Place names, successive letters": "Ounasvaara & Xxxxxx - ABCD (successive letter MIR pairs)",
       "Place names, successive letters" + TR: "Ounasvaara & Xxxxxx - ABCD by Tape face rule (successive letter MIR pairs)",
       "Place names, descriptive": "Ounasvaara & Xxxxxx - side-zenith-horizon (descriptive)",
       "Orientation-raypath": "Ounasvaara - orientation,raypath"}
DIMS = {"Alphas & nums": "AXL", "Successive letter MIR pairs": "AXL", "Descriptive": "AXLS",
        "Place names, alphas & nums": "AX", "Place names, successive letters": "AX", "Place names, descriptive": "AXS", "Orientation-raypath": ""}
for _s in list(DIMS):
    if _s + TR in SCHEMES: DIMS[_s + TR] = DIMS[_s]
OPTW = {"A": [("no arc", ""), ("arc", " arc")], "X": [("ext", "ext"), ("extension", "extension")],
        "L": [("supralat", ("supralat", "infralat")), ("supralateral", ("supralateral", "infralateral"))],
        "S": [("side", "side"), ("lateral", "lateral")]}
def render(t, a=0, x=0, l=0, s=0):
    return (t.replace("{A}", OPTW["A"][a][1]).replace("{X}", OPTW["X"][x][1]).replace("{SU}", OPTW["L"][l][1][0])
             .replace("{IN}", OPTW["L"][l][1][1]).replace("{S}", OPTW["S"][s][1]))

LETTERS = ("A marks the side arcs, where the light meets a horizontal face (the supralat A arcs enter through it, the infralat A arcs leave through it); B the zenith-nadir and horizon arcs, which use inclined faces only. "
           "1 and 2 are the MIR partners, 1 being the arc whose light meets a face of the upper half (3, 4 or 8) first.")
PLACE = "Xxxxxx is a slot for the place where the first infralat Ounasvaara-type arc is observed."
TEXT = {
 "Alphas & nums": ("Supralat or infralat, then a letter and a number: supralat Ounasvaara A1 (351), infralat Ounasvaara B2 (157). " + LETTERS + " The extensions take their arc's letter and number: supralat Ounasvaara B1 ext (4182).",
   "Short and systematic: the letter tells a side arc from a zenith-nadir or horizon arc, the number the MIR partner, and one pattern serves both the supralat and the infralat arcs. Supralat A1 (351) is the side arc seen with the sun above the horizon, and 1 is the upper arc in three of the four pairs.",
   "Letters to learn. The rule for 1 is the Tape face rule widened to the horizontal faces (351 counts its entry face 3, not face 5). For the infralat side arcs 1 is the lower arc (146, lower side). Reversed raypaths don't share the number in the side arcs: 351 (supralat A1) reversed is 153 (infralat A2), while 481 (supralat B1) reversed is 148 (infralat B1).",
   "Holds in flip: MIR partners keep their letter and number. The flip arcs have three raypaths each, so there are no apostrophe pairs."),
 "Alphas & nums" + TR: ("As the alphas & nums scheme, but numbered by the Tape face rule: 1 is the arc whose first inclined face is an upper one (4 or 8), as in the Tape arcs. Only the supralat side arcs change: supralat Ounasvaara A1 is 641 and A2 is 351.",
   "The same face rule as the Tape arcs, word for word. Reversed raypaths keep their letter and number (641, supralat A1, reversed is 146, infralat A1), and both side arcs numbered 1 are lower side arcs.",
   "Supralat A1 (641) needs the sun below the horizon; its partner A2 (351) is the one seen by day. 1 is the upper arc in only two of the four pairs.",
   "Holds in flip: MIR partners keep their letter and number."),
 "Successive letter MIR pairs" + TR: ("As the successive letter scheme, with each MIR pair ordered by the Tape face rule: supralat Ounasvaara A is 641 and B is 351. The rest are unchanged, and supralat Ounasvaara C is still 481.",
   "The Tape face rule, and reversed raypaths keep their letter (641, supralat A, reversed is 146, infralat A). The display log's supralat Ounasvaara C stays as it is.",
   "Supralat A (641) needs the sun below the horizon, and the letters mean nothing by themselves.",
   "Holds in flip: MIR partners keep successive letters."),
 "Successive letter MIR pairs": ("Supralat or infralat, then successive letters for the MIR pairs in table order: A and B the side arcs, C and D the zenith-nadir arcs (supralat) or the horizon arcs (infralat). Supralat Ounasvaara C is 481, the observed one.",
   "Matches the successive letter MIR pairs of the other tables, and the display log already uses it (supralat Ounasvaara C and its extension).",
   "Letters that mean nothing by themselves, and the same letters stand for different kinds of arc in the supralat and infralat sets.",
   "Holds in flip: MIR partners keep successive letters."),
 "Descriptive": ("Sky words with supralat or infralat: upper side supralat Ounasvaara (351), zenith supralat Ounasvaara (481), upper horizon infralat Ounasvaara (148). Zenith, nadir and horizon name the arcs that occur near the zenith-nadir arcs and the horizon arcs; side the rest, which lie generally on the sides.",
   "Says roughly where each arc lies, with no letters to learn and no new name to wait for.",
   "Long names, longest with the full words (upper side supralateral Ounasvaara extension). Upper side and lower side occur in both sets: only supralat or infralat tells upper side supralat Ounasvaara (351) from upper side infralat Ounasvaara (153).",
   "Holds in flip as inherited names: the sky words name the parent, not where the flip arc lies."),
 "Place names, alphas & nums": ("The supralat arcs keep the name Ounasvaara and the infralat arcs get the name of the place where the first of them is observed: Ounasvaara A1 (351), Xxxxxx A1 (146). " + PLACE + " Letters and numbers as in the alphas & nums scheme.",
   "Short, with no supralat or infralat, and each set gets a name of its own, earned by its first observation as Ounasvaara was.",
   "Unfinished until an infralat arc is observed, and two place names for one group: the names don't show that the infralat raypaths are the supralat ones reversed. Letters to learn, as in the alphas & nums scheme.",
   "Holds in flip: flip Ounasvaara A1, flip Xxxxxx A1."),
 "Place names, alphas & nums" + TR: ("As the place names, alphas & nums scheme, numbered by the Tape face rule: Ounasvaara A1 is 641 and A2 is 351; the Xxxxxx names are unchanged. " + PLACE,
   "Short, with the Tape face rule, and reversal keeps the letter and number across the two place names (Ounasvaara A1, 641, reversed is Xxxxxx A1, 146).",
   "Unfinished until an infralat arc is observed, and Ounasvaara A1 (641) needs the sun below the horizon.",
   "Holds in flip: flip Ounasvaara A1, flip Xxxxxx A1."),
 "Place names, successive letters" + TR: ("As the place names, successive letters scheme, ordered by the Tape face rule: Ounasvaara A is 641 and B is 351; Ounasvaara C is still 481. " + PLACE,
   "The shortest names, with the Tape face rule: Ounasvaara A reversed is Xxxxxx A.",
   "Unfinished until an infralat arc is observed, and Ounasvaara A (641) needs the sun below the horizon.",
   "Holds in flip: MIR partners keep successive letters."),
 "Place names, successive letters": ("Place names as in the place names, alphas & nums scheme, with successive letters for the MIR pairs: Ounasvaara A–D, Xxxxxx A–D. Ounasvaara C is 481, the observed one. " + PLACE,
   "The shortest names of all, and the display log's supralat Ounasvaara C stays Ounasvaara C with supralat dropped.",
   "Unfinished until an infralat arc is observed, and letters that mean nothing by themselves.",
   "Holds in flip: MIR partners keep successive letters."),
 "Place names, descriptive": ("Sky words with the place names: upper side Ounasvaara (351), zenith Ounasvaara (481), lower side Xxxxxx (146), upper horizon Xxxxxx (148). Zenith, nadir and horizon name the arcs that occur near the zenith-nadir arcs and the horizon arcs; side the rest. " + PLACE,
   "Says where each arc lies, with no letters to learn and no supralat or infralat.",
   "Unfinished until an infralat arc is observed. Upper side Ounasvaara and upper side Xxxxxx are different arcs; only the place name tells them apart.",
   "Holds in flip as inherited names: the sky words name the parent, not where the flip arc lies."),
 "Orientation-raypath": ("The orientation code and the raypath through alternate prism faces: Par 351, Par 3152 for its extension. The adjacent-face raypaths (381 and the like) draw the same arcs, only in narrow windows, and are left out of the names.",
   "Exact, and shows that the infralat arcs are the supralat ones reversed (Par 351, Par 153).",
   "A code rather than a name: the MIR pairs and the side, zenith-nadir and horizon kinds are not visible.",
   "Holds in flip, with one caveat: each flip arc has three raypaths and none of them draws the whole arc, so all three are given (Par 3761,3681,3571)."),
}
FLEAD = "As in the non-flip scheme, with \"flip\" before the whole name: {c0}, {c4}. Each flip arc has three raypaths, so none is split into apostrophe pairs."
FT = {
 "Alphas & nums": ("MIR partners keep their letter ({c0}, {c1}).", "The letter and number name the parent."),
 "Successive letter MIR pairs": ("MIR partners keep successive letters ({c0}, {c1}).", "Letters to learn."),
 "Descriptive": ("Each flip name points straight to its parent.", "The sky words name the parent, not where the flip arc lies: a flip arc is its parent mirrored through the horizon."),
 "Place names, alphas & nums": ("Each flip name points straight to its parent, and the place names carry over ({c0}, {c4}).", "Unfinished until an infralat arc is observed."),
 "Place names, successive letters": ("The shortest flip names ({c0}, {c4}).", "Unfinished until an infralat arc is observed; letters to learn."),
 "Alphas & nums" + TR: ("MIR partners keep their letter ({c1}, {c0}).", "The letter and number name the parent: flip supralat Ounasvaara A1 is the flip of 641."),
 "Successive letter MIR pairs" + TR: ("MIR partners keep successive letters ({c1}, {c0}).", "Letters to learn."),
 "Place names, alphas & nums" + TR: ("Each flip name points straight to its parent, and the place names carry over ({c1}, {c4}).", "Unfinished until an infralat arc is observed."),
 "Place names, successive letters" + TR: ("The shortest flip names ({c1}, {c4}).", "Unfinished until an infralat arc is observed; letters to learn."),
 "Place names, descriptive": ("Each flip name points straight to its parent.", "The sky words name the parent, not where the flip arc lies; unfinished until an infralat arc is observed."),
 "Orientation-raypath": ("Names every flip arc exactly.", "No generalist raypath, so all three are given: {c0}."),
}
OPTS = [
 ("\"arc\"", [("Ounasvaara", "\"arc\" left out, as observers usually do: supralat Ounasvaara A1, Xxxxxx A1.", "Short.", "Doesn't say what kind of halo it is."),
              ("Ounasvaara arc", "\"arc\" right after Ounasvaara or the place name: supralat Ounasvaara arc A1, Xxxxxx arc A1 ext.", "Says what kind of halo it is, like \"zenith arc\".", "Longer, for a word observers take for granted.")]),
 ("Extension word", [("ext", "The short form: supralat Ounasvaara A1 ext.", "Keeps long names shorter.", "An abbreviation rather than a word."),
                     ("extension", "The full word: supralat Ounasvaara A1 extension.", "A proper word, easier for newcomers.", "Makes the longest names longer still.")]),
 ("Supralat / infralat", [("supralat, infralat", "The short forms, coined in the nomenclature article: supralat Ounasvaara A1. Used by the schemes without place names.", "Short, and parallel to each other.", "Not yet used by anyone else, so readers may not recognise them."),
                          ("supralateral, infralateral", "The full words: supralateral Ounasvaara A1.", "Recognisable from the supralateral and infralateral arcs.", "Long, in names that are already long.")]),
 ("Side word", [("side", "For the arcs that lie generally on the sides: upper side Ounasvaara. Used by the descriptive schemes. Chosen over \"oblique\", which fits poorly since these arcs cross the light elevation level over a range of light elevations, and over \"lateral\" as a small departure from the usual terminology.", "Compact.", "Less familiar as a halo word than lateral."),
                ("lateral", "The usual halo word for generally on the sides: upper lateral Ounasvaara.", "Familiar from the supralateral and infralateral arcs.", "Next to supralat or infralat it repeats itself: upper lateral supralateral Ounasvaara.")]),
]

def head(ws, hs):
    for c, h in enumerate(hs, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP

def build(flip):
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet("Flip Ounasvaara arcs" if flip else "Ounasvaara arcs")
    sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); pv = wb.create_sheet("Preview")
    hdrs = [("Flip " + HDR[s]) if flip else HDR[s] for s in SCHEMES]
    extra = ["Raypath"] + ([] if flip else ["Adjacent-face raypath (negligible)"]) + ["Observation status", "Group", "Family", "Family (place-name schemes)",
             "Orientation class", "Rare", "Mark", "Log code"] + (["Flip of", "Apostrophe"] if flip else [])
    head(ws, ["code"] + hdrs + extra)
    rows = []
    for k, (lat, typ, num, e) in enumerate(ARCS):
        i = idx(lat, typ, num)
        if flip: rps = FLIP_EXT[i] if e else FLIP[i].split(",")
        else: rps = [EXT_M[i] if e else MAIN[i]]
        rows.append(((610 if flip else 590) + k, lat, typ, num, e, rps, (EXT_A[i] if e else ADJ[i]), 590 + k))
    pre = "flip " if flip else ""
    for k, (cd, lat, typ, num, e, rps, adj, parent) in enumerate(rows):
        r = k + 2
        ws.cell(r, 1, cd).font = N9
        for s, name in enumerate(SCHEMES):
            t = ("Par " + ",".join(rps)) if name == "Orientation-raypath" else pre + names(name, lat, typ, num, e)
            ws.cell(r, 2 + s, t).font = N9
        ray = ",".join(rps)
        fam = "Ounasvaara arc extensions" if e else "Ounasvaara arcs"
        famp = fam if lat == 0 else fam.replace("Ounasvaara", "Xxxxxx")
        vals = [ray] + ([] if flip else [adj]) + [None if flip else OBS.get(ray), ("FLIP " if flip else "") + "OUNASVAARA ARCS", pre + fam, pre + famp,
                "Parry orientation", "yes", None, None if flip else LOG.get(ray)] + ([parent, None] if flip else [])
        for j, v in enumerate(vals):
            c = ws.cell(r, 2 + len(SCHEMES) + j, v); c.font = N9
            if j == 0 or (j == 1 and not flip): c.number_format = "@"
    widths = [7] + [34 if sch.startswith("Descriptive") else 24 if sch == "Orientation-raypath" else 30 for sch in SCHEMES] + ([18] if flip else [11, 13]) + [11, 20, 26, 26, 15, 6, 6, 8] + ([8, 10] if flip else [])
    for k, w in enumerate(widths):
        ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
    ws.freeze_panes = "B2"

    def cname(k, s):
        cd, lat, typ, num, e, rps, _, _ = rows[k]
        return ("Par " + ",".join(rps)) if SCHEMES[s] == "Orientation-raypath" else render(pre + names(SCHEMES[s], lat, typ, num, e))
    if not flip:
        head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
        for s, name in enumerate(SCHEMES):
            for j, v in enumerate([hdrs[s], "Ounasvaara arcs", None, None, name, *TEXT[name], ME], 1):
                c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
        sw = (40, 14, 8, 8, 24, 70, 40, 45, 50, 16)
    else:
        head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the non-flip scheme it inherits from)", "Title shown to readers", "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"])
        for s, name in enumerate(SCHEMES):
            sub = lambda t: re.sub(r"\{c(\d+)\}", lambda m: cname(int(m.group(1)), s), t)
            idea = "The orientation code and all three flip raypaths: Par 3761,3681,3571; for the extensions Par 31762,31682,31572." if name == "Orientation-raypath" else FLEAD
            for j, v in enumerate([hdrs[s], "Flip Ounasvaara arcs", None, HDR[name], name, sub(idea), *[sub(x) for x in FT[name]], ME], 1):
                c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
        sw = (44, 16, 8, 40, 24, 70, 40, 45, 16)
    for col, w in zip("ABCDEFGHIJ", sw): sc.column_dimensions[col].width = w

    head(op, ["Choice", "Option", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    r = 2
    for choice, opts in OPTS:
        for o in opts:
            for j, v in enumerate([choice, *o, ME], 1):
                c = op.cell(r, j, v); c.font = N9; c.alignment = WRAP
            r += 1
    for col, w in zip("ABCDEF", (16, 22, 60, 36, 36, 16)): op.column_dimensions[col].width = w

    combos = []
    for s in SCHEMES:
        d = DIMS[s]
        def rec(i, cur):
            if i == len(d): combos.append((s, dict(cur))); return
            for v in range(2): cur[d[i]] = v; rec(i + 1, cur)
        rec(0, {})
    def lab(s, o): return s + "".join(f" · {OPTW[k][v][0]}" for k, v in o.items())
    head(pv, ["code"] + [lab(s, o) for s, o in combos])
    for k, row in enumerate(rows):
        pv.cell(k + 2, 1, row[0]).font = N9
        for j, (s, o) in enumerate(combos):
            t = ws.cell(k + 2, 2 + SCHEMES.index(s)).value
            pv.cell(k + 2, 2 + j, render(t, o.get("A", 0), o.get("X", 0), o.get("L", 0), o.get("S", 0))).font = N9
    for c in range(1, len(combos) + 2):
        pv.column_dimensions[pv.cell(1, c).column_letter].width = 7 if c == 1 else 30
        for rr in range(1, len(rows) + 2): pv.cell(rr, c).fill = GREY
    pv.freeze_panes = "B2"

    lines = ["How this workbook is laid out",
             f"• One row per {pre}Ounasvaara-group arc (codes {rows[0][0]}–{rows[-1][0]}, placeholders): supralat A1, A2, B1, B2, infralat A1, A2, B1, B2, then their extensions in the same order.",
             "• Names are stored with slots filled from the reader's options (Options tab): {A} = \"arc\" after Ounasvaara or the place name, or nothing; {X} = \"ext\" or \"extension\"; {SU} and {IN} = supralat and infralat, or the full words; {S} = \"side\" or \"lateral\". Preview shows the combinations each scheme uses, generated: look, don't edit.",
             "• Xxxxxx is not a reader option but a slot for the place where the first infralat Ounasvaara-type arc is observed. In the place-name schemes the infralat arcs form families of their own (Xxxxxx arcs, Xxxxxx arc extensions) within the Ounasvaara group: see Family (place-name schemes).",
             "• Letters: A = side arcs (the light meets a horizontal face), B = zenith-nadir and horizon arcs (inclined faces only); 1 = the MIR partner whose light meets a face of the upper half (3, 4 or 8) first, 2 = the lower half (5, 6 or 7). The schemes marked \"Tape face rule\" number by the first inclined face instead (4 or 8 = 1), as in the Tape arcs; this swaps only the supralat side arcs (641 becomes A1 or A, 351 A2 or B). The infralat raypaths are the supralat ones reversed.",
             ("• Flip names: \"flip\" before the whole name. Each flip arc has three raypaths, none drawing the whole arc, so none is split into apostrophe pairs and Orientation-raypath gives all three. "
              "The extension raypaths are written in full: Marko's 31762,682,572 = 31762,31682,31572. Flip infralat A2: 1468 in Marko's table corrected to 1486 (the MIR of 1573; his extension row already has 12486).") if flip else
             ("• Raypaths: the alternate prism face raypath in Raypath (used in the names), the adjacent one beside it. Both draw the same arc (faces 5 and 8, 4 and 7 are parallel), the adjacent one only in narrow windows: "
              "451 only at the 33° end (no dots at 31°), 176 and 183 only above 60° light elevation, 178 and 187 at 58°. The extensions' basal reflection is written second (3152, 1246)."),
             *HIER, STATUS, "• The raypath columns are formatted as text."]
    for rr, t in enumerate(lines, 1): lg.cell(rr, 1, t).font = B9 if rr == 1 else N9
    lg.column_dimensions["A"].width = 140
    fn = OUT + ("halo_names_flip_ounasvaara_arcs.xlsx" if flip else "halo_names_ounasvaara_arcs.xlsx")
    wb.save(fn)
    return rows, len(combos)

for fl in (False, True): print(build(fl)[1], "preview columns")
print("built")
