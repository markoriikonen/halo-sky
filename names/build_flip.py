import copy, re, sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import HIER
from flip_facts import ROWS, canon, mir, rev, BY_CANON, PARENTS

BASE = "/home/claude/names/halo_names_odd_radius_plate_arcs_schemes.xlsx"   # our authoritative non-flip table
OUT = "/home/claude/names/halo_names_flip_odd_radius_plate_arcs.xlsx"
GROUP = "Flip odd radius plate arcs"
ME = "Marko Riikonen"

bw = load_workbook(BASE)
bt = bw["Odd radius plate arcs"]
bs = bw["Schemes"]
brow = {bt.cell(r, 1).value: r for r in range(2, 200) if bt.cell(r, 1).value is not None}
NAMECOLS = list(range(2, 39))                       # the 37 name columns, same order as the non-flip tab
FACTS = ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Flip of", "Apostrophe"]
OBSERVED = {"23-1-25", "2-1-23"}                     # the two flip odd radius plate arcs seen so far

wb = Workbook()
legend = wb.active; legend.title = "How to fill in"
ws = wb.create_sheet(GROUP)
sc = wb.create_sheet("Schemes")

# group tab
ws.cell(1, 1, "code")
for c in NAMECOLS:
    h = ws.cell(1, c, "Flip " + bt.cell(1, c).value)
    src = bt.cell(1, c)
    h.font = copy.copy(src.font); h.alignment = copy.copy(src.alignment); h.fill = copy.copy(src.fill)
    ws.column_dimensions[h.column_letter].width = bt.column_dimensions[src.column_letter].width or 17
for k, name in enumerate(FACTS):
    h = ws.cell(1, 39 + k, name); h.font = Font(name="Arial", size=9, bold=True); h.alignment = Alignment(wrap_text=True, vertical="top")
ws.cell(1, 1).font = Font(name="Arial", size=9, bold=True)
body = Font(name="Arial", size=9)
for i, (code, parent, ap, rp) in enumerate(ROWS, start=2):
    pr = brow[parent]
    assert bt.cell(pr, 39).value == PARENTS[parent], (parent, bt.cell(pr, 39).value)   # our table and the derivation agree
    ws.cell(i, 1, code).font = body
    for c in NAMECOLS:
        base = bt.cell(pr, c).value
        if "(orientation,raypath)" in bt.cell(1, c).value or bt.cell(1, c).value.endswith("orientation,raypath"):
            name = "pla " + rp
        else:
            name = "flip " + base + ap
        cell = ws.cell(i, c, name); cell.font = body
        cell.fill = copy.copy(bt.cell(pr, c).fill)
    vals = [rp, "x" if rp in OBSERVED else None, "FLIP ODD RADIUS PLATE ARCS", "flip " + bt.cell(pr, 42).value,
            bt.cell(pr, 43).value, bt.cell(pr, 44).value, bt.cell(pr, 45).value, parent, ap or None]
    for k, v in enumerate(vals):
        cell = ws.cell(i, 39 + k, v); cell.font = body
        if k == 0: cell.number_format = "@"
ws.freeze_panes = "B2"
NROWS = len(ROWS) + 1

def name_of(code, col):
    r = next(i for i, row in enumerate(ROWS, start=2) if row[0] == code)
    return ws.cell(r, col).value
RP = {code: rp for code, _, _, rp in ROWS}
def fill(text, col):
    text = re.sub(r"\{r(\d+)\}", lambda m: RP[int(m.group(1))], text)
    return re.sub(r"\{c(\d+)\}", lambda m: name_of(int(m.group(1)), col), text)

# sanity checks behind the explanations
def code_of(rp): return BY_CANON[canon(rp)]
assert code_of(mir(RP[320])) == 322 and code_of(rev(RP[320])) == 327   # MIR keeps the apostrophe, reversal swaps it
assert code_of(rev(RP[344])) == 344                                      # flip 18° arcs are their own reverses                         # flip 18° arcs are their own reverses
assert [r[0] for r in ROWS if r[3] in OBSERVED] == [346, 349]

# explanations, keyed by the scheme's ending in the non-flip header
LEAD = ("As in the non-flip scheme, with \"flip\" before the parent arc's name and ' or '' for the two arcs of an apostrophe pair "
        "(' when the light reflects off the basal face on the other side from the parent's pyramid face, '' off the same side): "
        "{c320} ({r320}) and {c321} ({r321}). The 23° arcs have one flip arc each and no apostrophe: {c348} ({r348}).")
UPLO = "Upper and lower name the parent, not where the flip arc lies: a flip arc is its parent mirrored through the horizon."
T = {
 "(reverse raypaths have different letter)": (LEAD,
   "The letter still tells the raypath's direction, since a flip raypath enters through the same kind of face as its parent, and reverse raypaths still differ by letter. MIR partners keep their shared letter and apostrophe ({c320}, {c322}).",
   UPLO + " Reversing a flip raypath also swaps upper and lower and the apostrophe: the reverse of {c320} is {c327}."),
 "(common arcs A)": (LEAD,
   "Each flip name says at once which arc it is the flip of.",
   "A no longer marks the commoner arc: only two flip arcs have been seen, {c346} and {c349}, and neither is an A. " + UPLO),
 "(observability ranking)": (LEAD,
   "Short, and each flip name points straight to its parent.",
   "The letters rank the parents, not the flip arcs, so in flip they rank nothing: the two flip arcs seen so far are {c346} and {c349}, flips of a B and a C."),
 "(raypath rotation)": (LEAD,
   "The letters still mark MIR partners the same way: {c320} and {c322} are MIR partners, as their parents are.",
   "The ranking level of the names is lost, as in Observability ranking, and part of the geometry with it: the reverse of {c320} is {c327}, not a D. Turning a flip raypath round the crystal does not give flip raypaths, so the rotation itself has no flip counterpart."),
 "(successive letter MIR pairs, one of many possible versions)": (LEAD,
   "Works in flip: MIR partners keep successive letters and the same apostrophe ({c320}, {c322}).",
   "Letter, apostrophe and the order of the pairs all have to be learnt."),
 "upper-lower,entry face": (LEAD,
   "Still literally true: a flip raypath enters through the same kind of face as its parent ({c320}, {r320}).",
   UPLO + " The name doesn't say which basal face reflects, so the apostrophes have to."),
 "upper-lower,exit face": (LEAD,
   "Still literally true: the light leaves through the same kind of face as in the parent, although a pyramid exit moves to the other pyramid ({c324}, {r324}).",
   UPLO + " The name doesn't say which basal face reflects, so the apostrophes have to."),
 "entry-exit face vers 1": (LEAD,
   "The entry faces named stay true ({c320}, {r320}).",
   "The exit faces named turn false, because a flip raypath leaves through the other pyramid: {c324} leaves through the bottom pyramid ({r324}). The 20° and 35° arcs no longer stay within one pyramid ({c336}, {r336})."),
 "entry-exit face vers 2": (LEAD,
   "The entry faces named stay true ({c348}, {r348}).",
   "The exit faces named turn false: {c344} leaves through the top pyramid ({r344}), and {c350} through the top basal face ({r350})."),
 "orientation,raypath": ("The orientation code and the flip raypath: {c320}, {c321}. No apostrophes are needed: the reflecting face is in the raypath.",
   "Works fully in flip: the raypath tells the two arcs of an apostrophe pair apart, with no extra marks.",
   "Still a code rather than a name, and the three-face raypaths are longer to read."),
 "AB,12": (LEAD,
   "MIR partners still share the letter ({c320}, {c322}), and the letter still tells the kind of entry face.",
   "The numbers 1 and 2 are taken, so they can't serve as the spoken alternative to the apostrophes. For the prism-entry arcs the number turns false: {c324} leaves through the bottom pyramid ({r324})."),
 "upper-lower,primary-secondary": (LEAD,
   "Each flip name points straight to its parent.",
   "Primary and secondary describe the parents' prominence; in flip the only arcs seen so far are flips of secondary arcs ({c346}, {c349}). " + UPLO),
 "upper-lower,primary-secondary,shallowcave-deepcave": (LEAD,
   "The 23° flip arcs are their parents mirrored, so shallowcave and deepcave still describe their shapes.",
   "Primary and secondary describe the parents' prominence; of the two flip arcs seen so far, {c346} is the flip of a secondary arc. " + UPLO),
}
def scheme_key(header):
    hits = [k for k in T if header.endswith(k)]
    assert len(hits) == 1, (header, hits)
    return hits[0]

title_of = {bs.cell(r, 1).value: bs.cell(r, 5).value for r in range(2, bs.max_row + 1) if bs.cell(r, 1).value}
fam_of = {bs.cell(r, 1).value: bs.cell(r, 3).value for r in range(2, bs.max_row + 1) if bs.cell(r, 1).value}
heads = ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the non-flip scheme it inherits from)", "Title shown to readers",
         "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"]
for c, h in enumerate(heads, 1):
    cell = sc.cell(1, c, h); cell.font = Font(name="Arial", size=9, bold=True); cell.alignment = Alignment(wrap_text=True, vertical="top")
for i, c in enumerate(NAMECOLS, start=2):
    bh = bt.cell(1, c).value
    idea, good, bad = T[scheme_key(bh)]
    vals = ["Flip " + bh, GROUP, fam_of[bh], bh, title_of[bh], fill(idea, c), fill(good, c), fill(bad, c), ME]
    for k, v in enumerate(vals, 1):
        cell = sc.cell(i, k, v); cell.font = body; cell.alignment = Alignment(wrap_text=True, vertical="top")
for col, w in zip("ABCDEFGHI", (40, 20, 10, 40, 30, 70, 45, 55, 16)):
    sc.column_dimensions[col].width = w
sc.freeze_panes = "B2"

# legend
lines = [
 "How this workbook is laid out",
 "• Made from the non-flip table (halo_names_odd_radius_plate_arcs_schemes.xlsx), which is the authoritative one: change names there, and the flip names are made again from it.",
 "• One row per flip arc, codes 320–351. \"Flip of\" gives the parent's code in the non-flip table; \"Apostrophe\" tells the two arcs of an apostrophe pair apart (' = reflection off the basal face on the other side from the parent's pyramid face, '' = off the same side). The 23° arcs have one flip arc each and no apostrophe.",
 "• Each name is \"flip\" + the parent's name in the same scheme + the apostrophe. Orientation-raypath gives the flip raypath itself.",
 "• The column order and tints are those of the non-flip tab: terms plate arc (no tint), plate (red tint), parhelion (orange tint).",
 *HIER,
 "• Schemes: one row per name column. Idea is the same inheritance rule for all; Strengths and Weaknesses say how each scheme holds up in flip.",
 "• Observation status: x = observed, p = pending confirmation, ? = uncertain, empty = not observed.",
 "• The Raypath column is formatted as text, so values like 13-2-6 stay as typed.",
]
for r, t in enumerate(lines, 1):
    cell = legend.cell(r, 1, t); cell.font = Font(name="Arial", size=9, bold=(r == 1))
legend.column_dimensions["A"].width = 140
wb.save(OUT)
print("flip rows:", NROWS - 1, "schemes rows:", len(NAMECOLS))
