"""Odd radius Parry arcs (pyramidal crystals in Parry orientation) and their flip arcs.
Everything rests on oddparry_facts.py (geometry) and oddparry_side.json (traces made by oddparry_side.py)."""
import re, sys, json
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS, HIER
from oddparry_facts import all_raypaths, canon, mir, rev, fmt, M

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/"
TR = json.load(open(OUT + "oddparry_side.json"))
def P(s): return tuple(int(f) for f in s.split("-"))

# MIR pairs per radius in letter order: (1 = upper or upper side, 2 = its MIR partner)
PAIRS = {9: [("13-6", "16-3"), ("3-16", "6-13"), ("14-7", "15-8"), ("4-17", "5-18")],
         18: [("13-25", "16-24"), ("15-23", "14-26"), ("14-28", "15-27")],
         20: [("13-16", "16-13"), ("14-17", "15-18")],
         23: [("1-23", "1-26"), ("13-2", "16-2"), ("1-24", "1-25"), ("14-2", "15-2")],
         24: [("13-5", "16-4"), ("3-15", "6-14"), ("15-3", "14-6"), ("4-16", "5-13"), ("14-8", "15-7"), ("4-18", "5-17")],
         35: [("13-15", "16-14"), ("14-16", "15-13"), ("14-18", "15-17")]}
SIDE = {"13-6", "16-3", "14-7", "15-8", "4-16", "5-13", "14-16", "15-13"}       # across the light source's level
PLATE = {9: ["13-6", "3-16"], 18: ["13-25"], 20: ["13-16"], 23: ["1-23", "13-2"], 24: ["13-5", "3-15"], 35: ["13-15"]}

# ---- checks
rps = all_raypaths()
assert sorted(fmt(r) for r in rps) == sorted(x for prs in PAIRS.values() for p in prs for x in p)
UPH = {3, 4, 8}
def upface(rp):
    a, b = P(rp); f = a if a > 2 else b
    return f % 10 in UPH
for r, prs in PAIRS.items():
    for k, (u, l) in enumerate(prs):
        assert rps[canon(P(u))] == r and canon(mir(P(u))) == canon(P(l))
        fu, fl = TR[u]["f"], TR[l]["f"]
        if u in SIDE: assert l in SIDE and 0.4 < fu < 0.6 and upface(u) and not upface(l)
        else: assert fu >= 0.6 and fl <= 0.4, (u, fu)
    assert [prs[i][0] for i in range(len(PLATE[r]))] == PLATE[r]     # A (and B) = the plate arcs' raypaths
def rot(rp): return tuple(f if f < 3 else (f // 10) * 10 + (f % 10 - 3 + 1) % 6 + 3 for f in rp)
def pair_of(r, rp):
    c = canon(rp)
    return next(k for k, p in enumerate(PAIRS[r]) if c in (canon(P(p[0])), canon(P(p[1]))))
for r, prs in PAIRS.items():                     # the letters after the plate ones follow raypath rotation
    seen = []
    for start in PLATE[r]:
        x = P(start)
        for _ in range(6):
            k = pair_of(r, x)
            if k not in seen: seen.append(k)
            x = rot(x)
    order = [0, 1] if len(PLATE[r]) == 2 else [0]
    rest = [k for k in seen if k not in order]
    if len(PLATE[r]) == 2:                         # alternate the two rotation cycles: A, B, then C from A's cycle, D from B's ...
        ca = [k for k in rest if k in [pair_of(r, rot(P(PLATE[r][0]))), pair_of(r, rot(rot(P(PLATE[r][0]))))]]
        cb = [k for k in rest if k not in ca]
        merged = [x for pair in zip(ca, cb) for x in pair]
        assert merged == list(range(2, len(prs))), (r, merged)
    else:
        assert rest == list(range(1, len(prs))), (r, rest)

# ---- words
POS = {3: "top", 4: "upper", 8: "upper", 5: "lower", 7: "lower", 6: "bottom"}
def facew(f): return "basal" if f < 3 else f"{POS[f % 10]}-{'prism' if f < 10 else 'pyramid'}"
def entryw(rp):
    a, b = P(rp)
    return f"{facew(b)}-exit" if a < 3 else f"{facew(a)}-entry"
def skyw(rp, num):
    s = "upper" if num == 1 else "lower"
    return s + " side" if rp in SIDE else s

ARCS = []      # (r, letter index, num, raypath)
for r in sorted(PAIRS):
    for k, (u, l) in enumerate(PAIRS[r]):
        ARCS += [(r, k, 1, u), (r, k, 2, l)]
L = "ABCDEFGHIJKL"
SCHEMES = ["Alphas & nums", "Successive letter MIR pairs", "Sky position & letter", "Sky position & entry face", "Orientation-raypath"]
HDR = {"Alphas & nums": "OR Parry - AB,12 (alphas & num)", "Successive letter MIR pairs": "OR Parry - ABCD (successive letter MIR pairs)",
       "Sky position & letter": "OR Parry - upper-lower,AB", "Sky position & entry face": "OR Parry - upper-lower,entry face",
       "Orientation-raypath": "OR Parry - orientation,raypath"}
def name(s, r, k, num, rp):
    if s == "Alphas & nums": return f"{r}° Parry{{A}} {L[k]}{num}"
    if s == "Successive letter MIR pairs": return f"{r}° Parry{{A}} {L[2 * k + num - 1]}"
    if s == "Sky position & letter": return f"{skyw(rp, num)} {r}° Parry{{A}} {L[k]}"
    if s == "Sky position & entry face": return f"{skyw(rp, num)} {r}° {entryw(rp)} Parry{{A}}"
    return f"Par {rp}"
for s in SCHEMES[:-1]:
    for r in PAIRS:
        ns = [name(s, *a) for a in ARCS if a[0] == r]
        assert len(set(ns)) == len(ns), (s, r)
ARCW = [("Parry", ""), ("Parry arc", " arc")]
def render(t, a=0): return t.replace("{A}", ARCW[a][1])

# ---- flips: e-H-MIR(x), H = 3 or 6; split where both work. ' = H on the other side from the entry face (basal entry: the exit face)
def flips(rp):
    a, b = P(rp)
    fl = [x for x, _ in TR[rp]["flips"]]
    if len(fl) == 1: return [("", fl[0])]
    other = 6 if upface(rp) else 3
    return sorted([("'" if P(x)[1] == other else "''", x) for x in fl], key=lambda t: len(t[0]))
FROWS = []      # (arc index, apostrophe, raypath)
for i, (r, k, num, rp) in enumerate(ARCS):
    for ap, x in flips(rp): FROWS.append((i, ap, x))
for i, ap, x in FROWS:                          # MIR keeps the apostrophe
    r, k, num, rp = ARCS[i]
    j = next(j for j, a in enumerate(ARCS) if a[0] == r and a[1] == k and a[2] != num)
    partner = [y for jj, aa, y in FROWS if jj == j and aa == ap]
    assert len(partner) == 1 and canon(mir(P(x))) == canon(P(partner[0])), (x, partner)

TEXT = {
 "Alphas & nums": ("Radius, a letter for each MIR pair and a number for its two arcs: 9° Parry A1 (13-6), 9° Parry A2 (16-3). A and B are the raypaths of the odd radius plate arcs, with their letters there: in Parry orientation the plate arcs' two tiers are one raypath, and its MIR partner, the raypath turned upside down, is new. "
                   "The letters after the plate ones follow by turning the raypath round the crystal one face at a time (13-6 → 14-7 → 15-8 is pair C); at 9° and 24° the pyramid-entry pairs take A, C, E and the prism-entry pairs B, D, F, at 23° the basal-entry pairs A and C. "
                   "1 is the upper arc, lying mostly above the light source, 2 its MIR partner below; for the four pairs that lie at the sides, across the light source's level (9° A and C, 24° D, 35° B), 1 is the arc whose light enters through a face of the upper half.",
                   "Short and systematic: the odd radius Parry arcs with plate raypaths have the plate letters (9° Parry A1 and 9° plate arc A1 are both 13-6), and one rule gives the rest. 1 is the upper arc, as in the Parry and plate tables.",
                   "Letters to learn, up to F at 24°. Two pairs lie above the light source although their light enters through a lower face (18° B1, 15-23; 24° C1, 15-3), so a face rule would number them the other way."),
 "Successive letter MIR pairs": ("Successive letters for the MIR pairs, in the order of the alphas & nums scheme, the upper arc first: 9° Parry A and B (13-6, 16-3), C and D (3-16, 6-13), up to H at 9° and L at 24°.",
                   "Matches the successive letter MIR pairs of the other tables, with no numbers.",
                   "Many letters that mean nothing by themselves, and the plate letters are lost: 9° Parry C is the plate arcs' B raypath."),
 "Sky position & letter": ("Upper or lower in place of the number, and side for the four pairs that lie across the light source's level: upper side 9° Parry A (13-6), upper 9° Parry B (3-16), lower 9° Parry B (6-13). Letters as in the alphas & nums scheme.",
                   "Says where to look, and keeps the plate letters, as the plate tables' upper 9° plate arc A does.",
                   "The sky words are averages from a trace: some arcs swing from one side of the light source to the other as the light elevation changes. Side is needed only to keep the four side pairs apart."),
 "Sky position & entry face": ("Upper, lower or side and the face the light enters through: upper 9° top-prism-entry Parry (3-16), upper side 9° top-pyramid-entry Parry (13-6). Faces are named by their place round the crystal: top (3 and its pyramid faces), upper (4, 8), lower (5, 7), bottom (6). "
                   "The 23° arcs that enter through a basal face name the exit face instead: upper 23° top-pyramid-exit Parry (1-23).",
                   "Tells an experienced observer the raypath in words, as the plate tables' entry face scheme does, with no letters to learn.",
                   "Long, and \"upper\" can appear twice with two meanings: upper 24° upper-prism-entry Parry (4-18) lies above the light source and enters through face 4. The sky words are trace averages, as in the sky position & letter scheme."),
 "Orientation-raypath": ("The orientation code and the raypath: Par 13-6.",
                   "Exact, and the faces in the raypath give everything the other schemes put in words.",
                   "A code rather than a name, and it doesn't say where the arc lies."),
}
INFLIP = {
 "Alphas & nums": "Holds in flip: MIR partners keep their letter, number and apostrophe.",
 "Successive letter MIR pairs": "Holds in flip: MIR partners keep successive letters and the same apostrophe.",
 "Sky position & letter": "Holds in flip as inherited names: the sky word names the parent, not where the flip arc lies.",
 "Sky position & entry face": "Holds in flip as inherited names: the sky word and the face name the parent.",
 "Orientation-raypath": "Holds fully in flip: the flip raypath names the arc, apostrophe pairs included.",
}
FLEAD = ("As in the non-flip scheme, with \"flip\" before the whole name. A flip arc's raypath adds a reflection off a horizontal face (3 or 6) and moves the exit to its MIR face (4-17 → 4-6-18). "
         "Where both horizontal faces work, the flip arcs split into apostrophe pairs: ' when the light reflects off the horizontal face on the other side from the entry face, '' off the same side; for a basal entry, the exit face decides ({c0}; {c1}).")
FT = {
 "Alphas & nums": ("MIR partners keep their letter, number and apostrophe ({c0}, {c2}).", "The number names the parent's side, not where the flip arc lies: a flip arc is its parent mirrored through the horizon."),
 "Successive letter MIR pairs": ("MIR partners keep successive letters and the same apostrophe.", "Letters and apostrophes to learn."),
 "Sky position & letter": ("Each flip name points straight to its parent.", "The sky word names the parent, not where the flip arc lies."),
 "Sky position & entry face": ("Each flip name points straight to its parent.", "Very long with flip and an apostrophe; the sky word and face name the parent."),
 "Orientation-raypath": ("Names every flip arc exactly, with no apostrophes needed: the reflecting face is in the raypath.", "Still a code rather than a name."),
}

def head(ws, hs):
    for c, h in enumerate(hs, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
def legend(ws, lines):
    for rr, t in enumerate(lines, 1): ws.cell(rr, 1, t).font = B9 if rr == 1 else N9
    ws.column_dimensions["A"].width = 140
OPTS = [("\"arc\"", [("Parry", "\"arc\" left out, as in the Parry tables: 9° Parry A1.", "Short.", "Doesn't say what kind of halo it is."),
                     ("Parry arc", "\"arc\" after Parry: 9° Parry arc A1, flip upper 9° top-prism-entry Parry arc.", "Says what kind of halo it is, as 9° plate arc does.", "Longer.")])]
def options_and_preview(wb, names_of_rows, codes):
    op = wb.create_sheet("Options"); pv = wb.create_sheet("Preview")
    head(op, ["Choice", "Option", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    rr = 2
    for ch, opts in OPTS:
        for o in opts:
            for j, v in enumerate([ch, *o, ME], 1):
                c = op.cell(rr, j, v); c.font = N9; c.alignment = WRAP
            rr += 1
    for col, w in zip("ABCDEF", (12, 12, 60, 30, 30, 16)): op.column_dimensions[col].width = w
    combos = [(s, a) for s in SCHEMES[:-1] for a in (0, 1)] + [(SCHEMES[-1], 0)]
    head(pv, ["code"] + [s + ("" if s == "Orientation-raypath" else f" · {ARCW[a][0]}") for s, a in combos])
    for k, row in enumerate(names_of_rows):
        pv.cell(k + 2, 1, codes[k]).font = N9
        for j, (s, a) in enumerate(combos):
            pv.cell(k + 2, 2 + j, render(row[SCHEMES.index(s)], a)).font = N9
    for c in range(1, len(combos) + 2):
        pv.column_dimensions[pv.cell(1, c).column_letter].width = 7 if c == 1 else 34
        for rr in range(1, len(names_of_rows) + 2): pv.cell(rr, c).fill = GREY
    pv.freeze_panes = "B2"

HOW_COMMON = [
 "• Parry orientation, pyramidal crystals: c-axis horizontal, prism faces 3 (top) and 6 (bottom) horizontal, 4 and 8 the upper inclined faces, 5 and 7 the lower ones; basal faces 1 and 2 vertical; pyramid face jk sits at the j end beside prism face k (13 next to 3 at the 1 end).",
 "• The arcs are every two-face raypath through an odd radius wedge (9°, 18°, 20°, 23°, 24°, 35°), with raypaths that the crystal's symmetries carry into each other counted once: 44 arcs in 22 MIR pairs. Written with dashes (13-6) since pyramid faces have two digits.",
 "• Traced by Claude with directions only (n = 1.31, pyramid faces at 62° to the basal plane): the light elevation range is where the raypath works at all, and \"share above\" is the share of the arc above the light source's level over that range. "
 "Whether a real crystal lets the ray reach the exit face, and how bright the arc is, was not computed: some arcs may be too faint ever to see.",
]
def build():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet("Odd radius Parry arcs"); sc = wb.create_sheet("Schemes")
    hdrs = [HDR[s] for s in SCHEMES]
    head(ws, ["code"] + hdrs + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Light elevation range (trace)", "Share above the light source (trace)"])
    codes = [640 + i for i in range(len(ARCS))]
    rows = []
    for i, (r, k, num, rp) in enumerate(ARCS):
        names = [name(s, r, k, num, rp) for s in SCHEMES]; rows.append(names)
        ws.cell(i + 2, 1, codes[i]).font = N9
        for s, nm in enumerate(names): ws.cell(i + 2, 2 + s, nm).font = N9
        lo, hi = TR[rp]["range"]
        for j, v in enumerate([rp, None, "ODD RADIUS PARRY ARCS", f"{r}° Parry arcs", "Parry orientation, pyramid crystals", "yes", "O", f"{lo:+d}…{hi:+d}", TR[rp]["f"]]):
            c = ws.cell(i + 2, 2 + len(SCHEMES) + j, v); c.font = N9
            if j in (0, 7): c.number_format = "@"
    for k, w in enumerate([7, 16, 16, 22, 36, 14, 9, 11, 22, 14, 26, 6, 6, 14, 12]):
        ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
    ws.freeze_panes = "B2"
    head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
    for s, nm in enumerate(SCHEMES):
        for j, v in enumerate([hdrs[s], "Odd radius Parry arcs", None, None, nm, *TEXT[nm], INFLIP[nm], ME], 1):
            c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
    for col, w in zip("ABCDEFGHIJ", (32, 16, 8, 8, 22, 75, 40, 45, 35, 16)): sc.column_dimensions[col].width = w
    options_and_preview(wb, rows, codes)
    legend(lg, ["How this workbook is laid out",
                f"• One row per odd radius Parry arc, codes {codes[0]}–{codes[-1]} (placeholders until the h codes), by radius and letter; each radius is a family (9° Parry arcs). Observation status is empty for all: to fill in.",
                *HOW_COMMON,
                "• Letters and numbers: A and B are the odd radius plate arcs' raypaths with the plate letters; later letters follow raypath rotation (see Schemes). 1 = the arc lying above the light source; for the four side pairs (9° A and C, 24° D, 35° B), the arc whose light enters through a face of the upper half.",
                "• Names are stored with one slot, {A} = \" arc\" or nothing after Parry (Options tab). Preview shows both, generated: look, don't edit.",
                *HIER, STATUS, "• The Raypath and light elevation columns are formatted as text."])
    wb.save(OUT + "halo_names_odd_radius_parry_arcs.xlsx")
    return codes, rows

def build_flip(pcodes, prows):
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet("Flip odd radius Parry arcs"); sc = wb.create_sheet("Schemes")
    hdrs = ["Flip " + HDR[s] for s in SCHEMES]
    head(ws, ["code"] + hdrs + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Light elevation range (trace)", "Flip of", "Apostrophe"])
    codes = [700 + k for k in range(len(FROWS))]
    rows = []
    for k, (i, ap, x) in enumerate(FROWS):
        r = ARCS[i][0]
        names = ["Par " + x if nm == "Orientation-raypath" else "flip " + prows[i][s] + ap for s, nm in enumerate(SCHEMES)]
        rows.append(names)
        ws.cell(k + 2, 1, codes[k]).font = N9
        for s, nm in enumerate(names): ws.cell(k + 2, 2 + s, nm).font = N9
        lo, hi = dict(TR[ARCS[i][3]]["flips"])[x]
        for j, v in enumerate([x, None, "FLIP ODD RADIUS PARRY ARCS", f"flip {r}° Parry arcs", "Parry orientation, pyramid crystals", "yes", "O", f"{lo:+d}…{hi:+d}", pcodes[i], ap or None]):
            c = ws.cell(k + 2, 2 + len(SCHEMES) + j, v); c.font = N9
            if j in (0, 7): c.number_format = "@"
    for k, w in enumerate([7, 20, 20, 26, 40, 16, 10, 11, 24, 16, 26, 6, 6, 14, 8, 10]):
        ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
    ws.freeze_panes = "B2"
    # example slots: c0, c1 = an apostrophe pair (flips of 9° C1, 14-7); c2 = the MIR partner of c0
    c0 = next(k for k, f in enumerate(FROWS) if ARCS[f[0]][3] == "14-7" and f[1] == "'")
    c1 = next(k for k, f in enumerate(FROWS) if ARCS[f[0]][3] == "14-7" and f[1] == "''")
    c2 = next(k for k, f in enumerate(FROWS) if ARCS[f[0]][3] == "15-8" and f[1] == "'")
    ex = [c0, c1, c2]
    head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the non-flip scheme it inherits from)", "Title shown to readers", "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"])
    for s, nm in enumerate(SCHEMES):
        sub = lambda t: re.sub(r"\{c(\d)\}", lambda m: f"{render(rows[ex[int(m.group(1))]][s])}, {FROWS[ex[int(m.group(1))]][2]}", t)
        idea = "The orientation code and the flip raypath: Par 14-6-8, Par 14-3-8. No apostrophes are needed: the reflecting face is in the raypath." if nm == "Orientation-raypath" else FLEAD
        for j, v in enumerate([hdrs[s], "Flip odd radius Parry arcs", None, HDR[nm], nm, sub(idea), *[sub(t) for t in FT[nm]], ME], 1):
            c = sc.cell(s + 2, j, v); c.font = N9; c.alignment = WRAP
    for col, w in zip("ABCDEFGHI", (36, 18, 8, 32, 22, 75, 40, 45, 16)): sc.column_dimensions[col].width = w
    options_and_preview(wb, rows, codes)
    npairs = sum(1 for f in FROWS if f[1] == "'")
    legend(lg, ["How this workbook is laid out",
                f"• Made from the odd radius Parry table: one row per flip arc, codes {codes[0]}–{codes[-1]} (placeholders). \"Flip of\" gives the parent's code. Observation status is empty for all: to fill in.",
                *HOW_COMMON[:1],
                f"• A flip raypath adds a reflection off horizontal face 3 or 6 after the entry and moves the exit to its MIR face (13-6 → 13-6-3, 4-17 → 4-6-18 and 4-3-18). {npairs} parents have both and split into apostrophe pairs; the other {len(ARCS) - npairs} have one flip arc each, with no apostrophe.",
                "• Apostrophe: ' = the light reflects off the horizontal face on the other side from the entry face, '' = the same side; for a basal entry the exit face decides. This is the rule of the other flip tables, made definite for raypaths whose two faces lie on different sides (as the flip plate tables already do with the entry face). MIR partners keep the apostrophe.",
                "• Each name is \"flip\" + the parent's name in the same scheme + the apostrophe; Orientation-raypath gives the flip raypath itself.",
                *HIER, STATUS, "• The Raypath and light elevation columns are formatted as text."])
    wb.save(OUT + "halo_names_flip_odd_radius_parry_arcs.xlsx")
    return len(FROWS), npairs

pc, pr = build()
print("arcs", len(ARCS), "flips/pairs", build_flip(pc, pr))
