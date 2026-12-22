import re
from openpyxl import load_workbook
from openpyxl.styles import PatternFill

SRC = "/home/claude/names/in/mod2.xlsx"
OUT = "/home/claude/names/halo_names_odd_radius_plate_arcs_schemes.xlsx"
wb = load_workbook(SRC)
ws = wb["Odd radius plate arcs"]
s = wb["Schemes"]
NOFILL = PatternFill(fill_type=None)

def row_of(code):
    return next(r for r in range(2, 200) if ws.cell(r, 1).value == code)
def col_of(header):
    return next(c for c in range(1, 46) if ws.cell(1, c).value == header)

# 1. Way 1 in the Raypath rotation columns: B and D swap at 9° and 24°
ROT = [c for c in range(2, 39) if "(raypath rotation)" in str(ws.cell(1, c).value)]
OBS = [c for c in range(2, 39) if "(observability ranking)" in str(ws.cell(1, c).value)]
assert len(ROT) == 3 and len(OBS) == 3
for c in ROT:
    for a, b in [(302, 303), (306, 307)]:
        ra, rb = row_of(a), row_of(b)
        va, vb = ws.cell(ra, c).value, ws.cell(rb, c).value
        assert va.endswith(" B") and vb.endswith(" D"), (c, va, vb)
        ws.cell(ra, c).value = va[:-1] + "D"
        ws.cell(rb, c).value = vb[:-1] + "B"
for r, o in zip(ROT, OBS):
    assert all(ws.cell(x, r).value == ws.cell(x, o).value for x in range(2, 20)), "rotation and ranking should now agree"

# 2. the group tab's flagged cells are fixed: drop my notes there
for row in ws.iter_rows():
    for cell in row:
        if cell.comment and cell.comment.text.startswith("Claude:"):
            cell.comment = None

# 3. explanations in Schemes; {cNNN} = the name of halo NNN in that row's own column
TEXT = {
 "(raypath rotation)": {
  6: "No upper or lower: the letters follow the order in which a raypath turns around the crystal. In a vertical section of the crystal (faces 1, 13, 3, 23, 2, 26, 6, 16 round it), turn the raypath counterclockwise one face at a time, entry and exit faces together. One full turn passes all eight 9° and 23° arcs: 1-23, 13-2, 3-26, 23-6, 2-13, 23-1, 3-16, 13-6. Each radius takes its letters in this order, the 23° arcs from 1-23 ({c314}) and the 9° arcs from 13-6 ({c300}); the 24° arcs follow the 9° pattern. Combos of other radii are skipped (on a double pyramid without prism faces, the 20° arcs 23-26 and 13-16). The order turns out to be the order of how often the arcs are seen, so the names are the same as in Observability ranking.",
  7: "One geometric rule orders the arcs at every radius, so a letter marks the same kind of raypath everywhere: C is the MIR partner of A, D the reverse of A, and B the MIR partner of D. It also ranks the arcs by how often they are seen, so the common arcs are A and B: the same names work on two levels.",
  8: "The rule needs a drawing to explain, and the name says nothing about where the arc lies in the sky."},
 "(observability ranking)": {
  7: "Short, and the letter tells at once how rare an arc is. The ranking happens to follow the raypath rotation order, so the letters also mark the same kind of raypath at every radius.",
  8: "The name says nothing about the arc's place in the sky. New observations could upset the ranking, though the letters would still follow the raypath rotation."},
 "primary-secondary,shallowcave-deepcave": {
  7: "Words instead of letters for the 23° arcs, borrowing the shallowcave and deepcave terms of the Parry arcs."},
}
def fill_names(text, col):
    return re.sub(r"\{c(\d+)\}", lambda m: str(ws.cell(row_of(int(m.group(1))), col).value), text)

done = 0
for r in range(2, s.max_row + 1):
    h = s.cell(r, 1).value
    if not h:
        continue
    for key, cells in TEXT.items():
        if h.endswith(key):
            for c, t in cells.items():
                s.cell(r, c).value = fill_names(t, col_of(h))
            done += 1
    # every yellow draft is now settled: clear the marks and notes
    for c in range(1, 10):
        cell = s.cell(r, c)
        if cell.fill.fgColor.rgb == "FFFFFF00":
            cell.fill = NOFILL
        if cell.comment and cell.comment.text.startswith("Claude:"):
            cell.comment = None
print("scheme rows updated:", done)

# 4. legend: no Claude marks left
h = wb["How to fill in"]
for r in range(1, h.max_row + 1):
    v = h.cell(r, 1).value
    if v and v.startswith("• Yellow cells are Claude's"):
        h.cell(r, 1).value = "• Yellow cells, when there are any, are Claude's: names or explanations to check, each with a note."
wb.save(OUT)
