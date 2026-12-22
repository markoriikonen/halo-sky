import re, sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from parry_facts import PARENTS, LOGCODE, OBS, ROWS, canon, mir, rev, BY

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")

# the three schemes in Marko's sheet: header, title, names for 400..405
SCHEMES = [
 ("Parry - ABC,12 (alphas & num)", "Alphas & nums",
  ["Parry A1", "Parry A2", "Parry B1", "Parry B2", "Parry C1", "Parry C2"]),
 ("Parry - upper-lower,shallowcave-deepcave-vex (descriptive)", "Descriptive",
  ["upper shallowcave Parry", "lower shallowcave Parry", "upper deepcave Parry", "lower deepcave Parry", "upper vex Parry", "lower vex Parry"]),
 ("Parry - ABCDEF (successive letter MIR pairs)", "Successive letter MIR pairs",
  ["Parry A", "Parry B", "Parry C", "Parry D", "Parry E", "Parry F"]),
 ("Parry - ABCDEF (raypath rotation)", "Raypath rotation",            # 35, 64, 53, 46, 48, 57 -> A, D, E, B, F, C
  ["Parry A", "Parry D", "Parry E", "Parry B", "Parry F", "Parry C"]),
]
CODES = list(PARENTS)

TEXT = {   # idea, strengths, weaknesses, in flip
 "Alphas & nums": (
  "A letter for each MIR pair and a number for its two arcs: A for the shallowcave arcs (35, 64), B for the deepcave arcs (53, 46), C for the vex arcs (48, 57). 1 is the upper arc, 2 the lower, as in the odd radius plate arcs.",
  "Short and regular: the MIR pairs show in the shared letter, and the number gives the side.",
  "The letters mean nothing by themselves: A, B and C have to be learnt as shallowcave, deepcave and vex.",
  "Holds in flip: MIR partners keep their letter and apostrophe. The number names the parent's side, not where the flip arc lies, and the reverse of flip Parry A1 is flip Parry B2, while that of Parry A1 is Parry B1."),
 "Descriptive": (
  "Upper or lower, and the arc's shape: shallowcave and deepcave arcs are concave toward the light source, vex arcs convex (upper shallowcave Parry, 35; upper vex Parry, 48).",
  "Says what the arc looks like and on which side it lies, with no letters to learn. The shallowcave and deepcave words fit the 23° plate arcs too, which share these shapes.",
  "Longer than the letter schemes.",
  "Holds in flip for the shapes: the flip arcs are their parents mirrored, so the shape words still fit. Upper and lower name the parent arc, and reversing a flip raypath swaps them."),
 "Raypath rotation": (
  "No upper or lower: the letters follow the order in which a raypath turns around the crystal, as for the odd radius plate arcs. In the crystal's cross-section (faces 3, 4, 5, 6, 7, 8 round it), turn the raypath counterclockwise one face at a time, entry and exit faces together, starting from 35: 35, 46, 57, 64, 53, 48. All six combos are Parry arcs, so none is skipped.",
  "One geometric rule, the same as for the odd radius plate arcs, orders all six arcs, and the letters follow a fixed pattern: D is the MIR partner of A, E its reverse, B the MIR partner of E.",
  "Six letters that mean nothing by themselves, and the name doesn't say where the arc lies. The shallowcave and deepcave arcs get A, B, D and E, while the matching 23° plate arcs are A, B, C and D: on the plate crystal the combos in between are 20° arcs and are skipped.",
  "Partly holds in flip: MIR partners keep their letter pattern and apostrophe, but the reverse relation shifts (the reverse of flip Parry A is flip Parry B), and the rotation itself has no flip counterpart."),
 "Successive letter MIR pairs": (
  "No upper or lower: the two arcs of each MIR pair get successive letters, the upper arc first: A and B (35, 64), C and D (53, 46), E and F (48, 57). The odd radius plate arcs follow the same rule.",
  "The MIR pairing shows directly in the letters.",
  "Six letters that mean nothing by themselves, and the name doesn't say where the arc lies.",
  "Holds in flip: MIR partners keep successive letters and the same apostrophe."),
}
LEAD = ("As in the non-flip scheme, with \"flip\" before the parent arc's name. The vex arcs split into apostrophe pairs: ' when the light reflects off "
        "the horizontal face on the other side from the parent's inclined faces, '' off the same side ({c424}, {r424}; {c425}, {r425}). "
        "The shallowcave and deepcave arcs already use a horizontal face and have one flip arc each, with no apostrophe ({c420}, {r420}).")
FTEXT = {
 "Alphas & nums": (LEAD,
  "MIR partners keep their letter and apostrophe ({c424}, {c426}), and the letter still tells the arc's shape, since a flip arc is its parent mirrored.",
  "The number names the parent's side, not where the flip arc lies: a flip arc is its parent mirrored through the horizon. Reversal no longer follows the parents: the reverse of {c420} is {c423}, while that of {b400} is {b402}."),
 "Descriptive": (LEAD,
  "The shape words still hold: the flip arcs are their parents mirrored, so shallowcave, deepcave and vex still describe them.",
  "Upper and lower name the parent, not where the flip arc lies: a flip arc is its parent mirrored through the horizon. Reversing a flip raypath swaps upper and lower: the reverse of {c420} is {c423}."),
 "Raypath rotation": (LEAD,
  "The letters still mark MIR partners the same way: {c420} and {c421} are MIR partners, as their parents are.",
  "The reverse relation shifts: the reverse of {c420} is {c423}, while that of {b400} is {b402}. Turning a flip raypath round the crystal does not give flip raypaths, so the rotation itself has no flip counterpart."),
 "Successive letter MIR pairs": (LEAD,
  "Works in flip: MIR partners keep successive letters and the same apostrophe ({c424}, {c426}).",
  "Letters and apostrophes all have to be learnt."),
}
# the facts the texts rest on
RP = {r[0]: r[3] for r in ROWS}
assert BY[canon(mir(RP[424]))] == 426 and BY[canon(rev(RP[420]))] == 423
assert {canon(rev(PARENTS[400]))} == {canon(PARENTS[402])}
assert BY[canon(mir(RP[420]))] == 421   # flip A and flip D are MIR partners

def header_row(ws, heads):
    for c, h in enumerate(heads, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP

def legend(ws, lines):
    for r, t in enumerate(lines, 1):
        ws.cell(r, 1, t).font = B9 if r == 1 else N9
    ws.column_dimensions["A"].width = 140

# ---------- Parry arcs ----------
wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
ws = wb.create_sheet("Parry arcs"); sc = wb.create_sheet("Schemes")
FACT = ["Raypath", "Observation status", "Group", "Subgroup", "Orientation class", "Rare", "Mark", "Log code"]
header_row(ws, ["code"] + [s[0] for s in SCHEMES] + FACT)
for i, code in enumerate(CODES, start=2):
    ws.cell(i, 1, code).font = N9
    for k, s in enumerate(SCHEMES):
        ws.cell(i, 2 + k, s[2][i - 2]).font = N9
    vals = [PARENTS[code], OBS.get(code), "PARRY ARCS", None, "Parry", "yes", None, LOGCODE[code]]
    for k, v in enumerate(vals):
        cell = ws.cell(i, 2 + len(SCHEMES) + k, v); cell.font = N9
        if k == 0: cell.number_format = "@"
for col, w in zip("ABCDEFGHIJKLM", (7, 18, 26, 18, 18, 9, 11, 13, 9, 11, 6, 6, 9)):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "B2"
header_row(sc, ["Column header (exactly as in the group tab)", "Group", "Family", "Based on", "Title shown to readers",
                "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
for i, (h, title, _) in enumerate(SCHEMES, start=2):
    idea, good, bad, flip = TEXT[title]
    for k, v in enumerate([h, "Parry arcs", "Parry arcs", None, title, idea, good, bad, flip, ME], 1):
        cell = sc.cell(i, k, v); cell.font = N9; cell.alignment = WRAP
for col, w in zip("ABCDEFGHIJ", (34, 12, 10, 10, 22, 60, 40, 40, 45, 16)):
    sc.column_dimensions[col].width = w
legend(lg, [
 "How this workbook is laid out",
 "• One row per Parry arc (codes 400–405, placeholders until the numeric halo codes are set), one column per naming scheme, then the facts. \"Log code\" is the arc's code in the Display Log.",
 "• Schemes: one row per name column, with the idea, strengths, weaknesses and how the scheme holds up for the flip Parry arcs.",
 "• Observation status: x = observed, p = pending confirmation, ? = uncertain, empty = not observed.",
 "• The Raypath column is formatted as text, so values like 35 stay as typed.",
])
wb.save("/home/claude/names/halo_names_parry_arcs.xlsx")

# ---------- flip Parry arcs ----------
fw = Workbook(); fl = fw.active; fl.title = "How to fill in"
fs = fw.create_sheet("Flip Parry arcs"); fsc = fw.create_sheet("Schemes")
FFACT = ["Raypath", "Observation status", "Group", "Subgroup", "Orientation class", "Rare", "Mark", "Flip of", "Apostrophe"]
header_row(fs, ["code"] + ["Flip " + s[0] for s in SCHEMES] + FFACT)
FOBS = {"538": "?"}                                   # ❓ in Marko's sheet
name = {}
for i, (code, parent, ap, rp) in enumerate(ROWS, start=2):
    fs.cell(i, 1, code).font = N9
    for k, s in enumerate(SCHEMES):
        n = "flip " + s[2][CODES.index(parent)] + ap
        fs.cell(i, 2 + k, n).font = N9; name[(code, k)] = n
    vals = [rp, FOBS.get(rp), "FLIP PARRY ARCS", None, "Parry", "yes", None, parent, ap or None]
    for k, v in enumerate(vals):
        cell = fs.cell(i, 2 + len(SCHEMES) + k, v); cell.font = N9
        if k == 0: cell.number_format = "@"
for col, w in zip("ABCDEFGHIJKLMN", (7, 20, 28, 20, 20, 9, 11, 16, 9, 11, 6, 6, 8, 10)):
    fs.column_dimensions[col].width = w
fs.freeze_panes = "B2"
header_row(fsc, ["Column header (exactly as in the group tab)", "Group", "Family", "Based on (the non-flip scheme it inherits from)",
                 "Title shown to readers", "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"])
def fill(t, k):
    t = re.sub(r"\{r(\d+)\}", lambda m: RP[int(m.group(1))], t)
    t = re.sub(r"\{b(\d+)\}", lambda m: SCHEMES[k][2][CODES.index(int(m.group(1)))], t)
    return re.sub(r"\{c(\d+)\}", lambda m: name[(int(m.group(1)), k)], t)
for k, (h, title, _) in enumerate(SCHEMES):
    idea, good, bad = FTEXT[title]
    for j, v in enumerate(["Flip " + h, "Flip Parry arcs", "Parry arcs", h, title, fill(idea, k), fill(good, k), fill(bad, k), ME], 1):
        cell = fsc.cell(k + 2, j, v); cell.font = N9; cell.alignment = WRAP
for col, w in zip("ABCDEFGHI", (38, 14, 10, 34, 22, 70, 45, 55, 16)):
    fsc.column_dimensions[col].width = w
legend(fl, [
 "How this workbook is laid out",
 "• Made from the Parry table (halo_names_parry_arcs.xlsx): change names there, and the flip names are made again from it.",
 "• One row per flip Parry arc, codes 420–427 (placeholders). \"Flip of\" gives the parent's code; \"Apostrophe\" tells the two arcs of an apostrophe pair apart "
 "(' = reflection off the horizontal face on the other side from the parent's inclined faces, '' = off the same side; horizontal faces are 3 and 6). "
 "Only the vex arcs split; the shallowcave and deepcave arcs have one flip arc each.",
 "• Each name is \"flip\" + the parent's name in the same scheme + the apostrophe.",
 "• Observation status: x = observed, p = pending confirmation, ? = uncertain (538, ❓ in Marko's sheet), empty = not observed. No flip Parry arc is observed yet.",
 "• The Raypath column is formatted as text.",
])
fw.save("/home/claude/names/halo_names_flip_parry_arcs.xlsx")
print("ok")
