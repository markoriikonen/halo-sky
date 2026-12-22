from openpyxl import load_workbook
P = "/home/claude/names/halo_names_odd_radius_plate_arcs_schemes.xlsx"
wb = load_workbook(P); ws = wb["Odd radius plate arcs"]; s = wb["Schemes"]
row = {ws.cell(r, 1).value: r for r in range(2, 20)}
H = {c: ws.cell(1, c).value for c in range(2, 39)}
AN = [c for c, h in H.items() if h.endswith("AB,12")]
MP = [c for c, h in H.items() if "(successive letter MIR pairs" in h]
SIDE = [c for c, h in H.items() if h.endswith("(reverse raypaths have different letter)")]
assert len(AN) == len(MP) == len(SIDE) == 3
r316, r317 = row[316], row[317]                       # 13-2 lower deepcave, 23-1 upper deepcave
for c in AN + MP:
    a, b = ws.cell(r316, c).value, ws.cell(r317, c).value
    ws.cell(r316, c).value, ws.cell(r317, c).value = b, a
# check the rule now holds at every radius, in every family: 1 / first letter of a pair = upper arc
for fam in range(3):
    side = {code: ("upper" if ws.cell(r, SIDE[fam]).value.startswith("upper") else "lower" if ws.cell(r, SIDE[fam]).value.startswith("lower") else None) for code, r in row.items()}
    for code, r in row.items():
        n = ws.cell(r, AN[fam]).value
        if side[code] and n[-1] in "12":
            assert (n[-1] == "1") == (side[code] == "upper"), (code, n, side[code])
    for code, r in row.items():
        l = ws.cell(r, MP[fam]).value[-1]
        if side[code] and l in "ABCD":
            assert (l in "AC") == (side[code] == "upper"), (code, ws.cell(r, MP[fam]).value, side[code])
print("23° swapped; 1 and the first letter of each pair mark the upper arc everywhere")
# state the rule in the explanations
for r in range(2, s.max_row + 1):
    h = s.cell(r, 1).value or ""
    if h.endswith("AB,12"):
        v = s.cell(r, 6).value; a = "are told apart by 1 and 2 ("
        assert a in v; s.cell(r, 6).value = v.replace(a, "are told apart by 1 for the upper arc and 2 for the lower (")
    if "(successive letter MIR pairs" in h:
        v = s.cell(r, 6).value; a = "Which pair comes first and the order within a pair are choices; this is one of several possible versions."
        assert a in v; s.cell(r, 6).value = v.replace(a, "The upper arc comes first in each pair, as in the Parry arcs; which pair comes first is a choice, so this is one of several possible versions.")
# observation status key
h = wb["How to fill in"]
h.cell(h.max_row + 1, 1).value = "• Observation status: x = observed, p = pending confirmation, ? = uncertain, empty = not observed."
wb.save(P)
