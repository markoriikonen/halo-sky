from openpyxl import load_workbook
from openpyxl.styles import Font, Alignment
P = "/home/claude/names/halo_names_odd_radius_plate_arcs_schemes.xlsx"
wb = load_workbook(P); s = wb["Schemes"]
assert s.cell(1, 9).value == "Proposed by"
NOTE = {
 "(reverse raypaths have different letter)": "Partly holds in flip: the letters still tell the raypath's direction and MIR partners keep their letter, but upper and lower name the parent arc, and reversing a flip raypath swaps upper and lower.",
 "(common arcs A)": "Loses its meaning in flip: A marks the commoner parent, not the commoner flip arc; neither flip arc seen so far is an A.",
 "(observability ranking)": "Loses its meaning in flip: the letters rank the parents, not the flip arcs; the two flip arcs seen so far are flips of a B and a C.",
 "(raypath rotation)": "Partly holds in flip: the letters still mark MIR partners, but the ranking level is lost, the reverse of A' is B' rather than D', and the rotation itself has no flip counterpart.",
 "(successive letter MIR pairs, one of many possible versions)": "Holds in flip: MIR partners keep successive letters, the apostrophe swapping as MIR swaps the top and bottom faces.",
 "upper-lower,entry face": "Holds in flip: a flip raypath enters through the same kind of face as its parent. Upper and lower name the parent arc.",
 "upper-lower,exit face": "Holds in flip: the light leaves through the same kind of face, though a pyramid exit moves to the other pyramid. Upper and lower name the parent arc.",
 "entry-exit face vers 1": "Partly holds in flip: the entry faces named stay true, but the exit pyramids named turn false, since a flip raypath leaves through the other pyramid.",
 "entry-exit face vers 2": "Partly holds in flip: the entry faces named stay true, but the exit faces named turn false, since a flip raypath leaves through the other pyramid or basal face.",
 "orientation,raypath": "Holds fully in flip: the flip raypath names the arc, apostrophe pairs included, with no extra marks.",
 "AB,12": "Partly holds in flip: MIR partners keep their letter, but the number turns false for the prism-entry arcs, and 1 and 2 can't double as the spoken form of the apostrophes.",
 "upper-lower,primary-secondary": "Loses its meaning in flip: primary and secondary describe the parents, and the flip arcs seen so far are flips of secondary arcs.",
 "upper-lower,primary-secondary,shallowcave-deepcave": "Mostly loses its meaning in flip, as Primary-secondary does, though the cave terms still describe the 23° flip arcs' shapes.",
}
s.insert_cols(9)
h = s.cell(1, 9, "In flip"); h.font = Font(name="Arial", size=9, bold=True); h.alignment = Alignment(wrap_text=True, vertical="top")
n = 0
for r in range(2, s.max_row + 1):
    head = s.cell(r, 1).value
    if not head: continue
    keys = [k for k in NOTE if head.endswith(k)]
    assert len(keys) == 1, (head, keys)
    c = s.cell(r, 9, NOTE[keys[0]]); c.font = Font(name="Arial", size=9); c.alignment = Alignment(wrap_text=True, vertical="top")
    n += 1
s.column_dimensions["I"].width = 45; s.column_dimensions["J"].width = 16
wb.save(P); print("flip notes:", n)
