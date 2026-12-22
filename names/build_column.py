"""Odd radius column arcs (column orientation, pyramid crystals). Two terms: column arc, tangent arc. No flip arcs."""
import sys, itertools, math
sys.path.insert(0, "/home/claude/names")
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
TINT = PatternFill("solid", fgColor="E6B8AF")
OUT = "/home/claude/names/"

# radius, letter, raypath, observed, display log code  (Marko's table; 23° B raypath naming corrected from col 1-23 to col 13-2)
ARCS = [(9, "A", "3-26", "x", "9CA"), (9, "B", "13-6", "x", "9CB"), (18, "", "13-25", "x", "18C"), (20, "", "13-16", "x", "20C"),
        (23, "A", "1-23", None, None), (23, "B", "13-2", None, None), (24, "A", "3-25", "x", "24CA"), (24, "B", "13-5", "x", "24CB"),
        (35, "", "13-15", "x", "35C")]

# ---- checks: radius from the wedge, and A/B = reversed raypaths
n = 1.31; T = math.radians(61.96)          # pyramid face at 62° to the basal plane
def normal(f):
    f = int(f)
    if f in (1, 2): return np.array([0, 0, 1.0 if f == 1 else -1.0])
    side, z = f % 10, (0 if f < 10 else (1 if f < 20 else -1))
    a = math.radians(60 * (side - 3))
    if z == 0: return np.array([math.cos(a), math.sin(a), 0])
    return np.array([math.sin(T) * math.cos(a), math.sin(T) * math.sin(a), z * math.cos(T)])
def radius(rp):
    e, x = rp.split("-"); alpha = 180 - math.degrees(math.acos(normal(e) @ normal(x)))
    return 2 * math.degrees(math.asin(n * math.sin(math.radians(alpha / 2)))) - alpha
FACES = [1, 2] + list(range(3, 9)) + list(range(13, 19)) + list(range(23, 29))
def perm(fn): return {f: fn(f) for f in FACES}
def rot(f):  return f if f < 3 else (f // 10) * 10 + ((f % 10 - 3 + 1) % 6 + 3)
def mir(f):  return f if f < 3 else (f // 10) * 10 + ((3 - (f % 10 - 3)) % 6 + 3)
def flipc(f): return {1: 2, 2: 1}.get(f, f + 10 if 13 <= f <= 18 else f - 10 if 23 <= f <= 28 else f)
GROUP = {tuple(sorted(perm(lambda f: f).items()))}
gens = [perm(rot), perm(mir), perm(flipc)]
frontier = [perm(lambda f: f)]
while frontier:
    new = []
    for g in frontier:
        for h in gens:
            c = {f: h[g[f]] for f in FACES}; k = tuple(sorted(c.items()))
            if k not in GROUP: GROUP.add(k); new.append(c)
    frontier = new
assert len(GROUP) == 24
def orbit(rp): return {tuple(dict(g)[int(f)] for f in rp.split("-")) for g in GROUP}
for r, L, rp, *_ in ARCS:
    assert abs(radius(rp) - r) < 1.0, (rp, radius(rp))
    rev = tuple(int(f) for f in rp.split("-"))[::-1]
    if not L: assert rev in orbit(rp), rp                       # single arcs: their own reverse
for r in (9, 23, 24):
    a, b = [rp for rr, L, rp, *_ in ARCS if rr == r]
    assert tuple(int(f) for f in a.split("-"))[::-1] in orbit(b) and tuple(int(f) for f in a.split("-"))[::-1] not in orbit(a)
    assert a.split("-")[0] in ("1", "3") and int(b.split("-")[0]) > 10   # A enters prism/basal, B enters pyramid

def entry(rp):
    f = int(rp.split("-")[0]); return "basal" if f < 3 else "prism" if f < 10 else "pyramid"
TERMS = [("col", "column arc", "column arcs"), ("tan", "tangent arc", "tangent arcs")]
def name(s, r, L, rp, term):
    if s == "Alphas": return f"{r}° {term} {L}".strip()
    if s == "Entry face": return f"{r}° {entry(rp)}-entry {term}" if L else f"{r}° {term}"
    return f"col {rp}"
SCHEMES = [("Alphas", "AB"), ("Entry face", "entry face"), ("Orientation-raypath", "orientation,raypath")]
TEXT = {
 "Alphas": ("Radius, term and a letter where a radius has two arcs: 9° column arc A (3-26), 9° column arc B (13-6), 18° column arc (13-25). A: the light enters through a prism or basal face and leaves through a pyramid face; B: the other way round. "
            "The two arcs of a radius are each other's reversed raypaths; the 18°, 20° and 35° raypaths are their own reverses, so those radii have one arc each.",
            "Short, already used in the display log, and one rule sets the letter at every radius, readable from the raypath: A starts with a prism or basal face.",
            "Letters to learn. The plate tables letter the same raypaths the other way at 9° and 24°: 9° plate arc A is 13-6, the raypath of 9° column arc B."),
 "Entry face": ("The entry face in words where a radius has two arcs: 9° prism-entry column arc (3-26), 9° pyramid-entry column arc (13-6), 23° basal-entry column arc (1-23); the single arcs keep the plain name (18° column arc).",
            "Says in words what the letters encode, and matches the entry face scheme of the plate tables: the same raypath gets the same entry word (9° pyramid-entry plate arc and column arc are both 13-6).",
            "Longer, and prism-entry and pyramid-entry are technical words for most observers."),
 "Orientation-raypath": ("The orientation code and the raypath: col 3-26, col 13-6.",
            "Exact, with no letters to learn; the two arcs of a radius show as reversed raypaths.",
            "A code rather than a name."),
}
NOFLIP = "No flip arcs: the crystal turns freely about its horizontal c-axis, so no face stays horizontal."

wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
ws = wb.create_sheet("Odd radius column arcs"); sc = wb.create_sheet("Schemes")
cols = [(s, short, t) for t in TERMS for s, short in SCHEMES if not (s == "Orientation-raypath" and t[0] != "col")]
hdr = lambda s, short, t: f"OR {t[0]} - {short}"
heads = ["code"] + [hdr(*c) for c in cols] + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code"]
for c, h in enumerate(heads, 1):
    cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for k, (r, L, rp, obs, log) in enumerate(ARCS):
    row = k + 2
    ws.cell(row, 1, 630 + k).font = N9
    for j, (s, short, t) in enumerate(cols):
        cell = ws.cell(row, 2 + j, name(s, r, L, rp, t[1])); cell.font = N9
        if t[0] == "tan": cell.fill = TINT
    vals = [rp, obs, "ODD RADIUS COLUMN ARCS", f"{r}° column arcs", "Column orientation, pyramid crystals", "yes", "O", log]
    for j, v in enumerate(vals):
        cell = ws.cell(row, 2 + len(cols) + j, v); cell.font = N9
        if j == 0: cell.number_format = "@"
for k, w in enumerate([7] + [26] * len(cols) + [9, 11, 24, 22, 30, 6, 6, 8]):
    ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
ws.freeze_panes = "B2"

for c, h in enumerate(["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"], 1):
    cell = sc.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for k, (s, short, t) in enumerate(cols):
    idea, st, wk = TEXT[s]
    if t[0] == "tan": idea = idea.replace("column arc", "tangent arc").replace("col 3-26, col 13-6", "col 3-26")
    based = None if t[0] == "col" else hdr(s, short, TERMS[0])
    for j, v in enumerate([hdr(s, short, t), "Odd radius column arcs", t[2], based, s, idea, st, wk, NOFLIP, ME], 1):
        cell = sc.cell(k + 2, j, v); cell.font = N9; cell.alignment = WRAP
for col, w in zip("ABCDEFGHIJ", (30, 20, 12, 30, 18, 70, 45, 45, 30, 16)): sc.column_dimensions[col].width = w

lines = ["How this workbook is laid out",
         "• One tab per group (here: Odd radius column arcs). One row per halo, its code in column A (630–638, placeholders).",
         "• One column per naming scheme, in two terms: column arc (no tint) and tangent arc (red tint). The term works as plate arc, plate and parhelion do in the plate tables: the reader picks one, and the family heading follows it (9° column arcs or 9° tangent arcs). Each radius is a family, as in the plate tables; a family with a single halo (18°, 20°, 35°) gets no heading of its own on the site. "
         "Column arc names the orientation, as plate arc does; tangent arc ties these arcs to the 22° and 46° tangent arcs of the same crystals, as parhelion ties the plate arcs to the 22° parhelia. Orientation-raypath has no term word, so it appears once.",
         "• Letters: A = the light enters through a prism or basal face and leaves through a pyramid face, B = the other way round. A and B of a radius are each other's reversed raypaths (in column orientation 13-6 is 3-26 reversed); the 18°, 20° and 35° raypaths are their own reverses, so those radii have one arc each.",
         "• In column orientation the plate tables' MIR partners are one raypath (13-6 and 23-6, 3-26 and 3-16), so there are no MIR pairs and no flip arcs.",
         "• After the name columns come the halo's other facts (Raypath, Observation status, Group, Family, Orientation class, Rare, Mark, Log code). The 23° arcs are unobserved and have no log code.",
         "• The Schemes tab has one row per name column, with its term, explanation, strengths and weaknesses. The header in column A must match the group tab's header exactly.",
         STATUS, "• The Raypath column is formatted as text, so values like 13-6 stay as typed (Excel otherwise turns them into dates)."]
for rr, t in enumerate(lines, 1): lg.cell(rr, 1, t).font = B9 if rr == 1 else N9
lg.column_dimensions["A"].width = 140
wb.save(OUT + "halo_names_odd_radius_column_arcs.xlsx")
print("built", [round(radius(a[2]), 1) for a in ARCS])
