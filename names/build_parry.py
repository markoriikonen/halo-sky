"""Builds the Parry, flip Parry, Hastings and flip Hastings naming workbooks from parry_family.py."""
import re, sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from parry_family import check
from hierarchy_text import HIER

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
OUTDIR = "/home/claude/names/"

# names per scheme for the six parents (A1 A2 B1 B2 C1 C2 = 35 64 53 46 48 57); {W} = Parry or Hastings, {R} = raypath
SCHEMES = [
 ("ABC,12 (alphas & num)", "Alphas & nums", ["{W} A1", "{W} A2", "{W} B1", "{W} B2", "{W} C1", "{W} C2"]),
 ("upper-lower,shallowcave-deepcave-vex (descriptive)", "Descriptive",
  ["upper shallowcave {W}", "lower shallowcave {W}", "upper deepcave {W}", "lower deepcave {W}", "upper vex {W}", "lower vex {W}"]),
 ("ABCDEF (successive letter MIR pairs)", "Successive letter MIR pairs", ["{W} A", "{W} B", "{W} C", "{W} D", "{W} E", "{W} F"]),
 ("ABCDEF (raypath rotation)", "Raypath rotation", ["{W} A", "{W} D", "{W} E", "{W} B", "{W} F", "{W} C"]),   # rotation 35 46 57 64 53 48
 ("orientation,raypath", "Orientation-raypath", ["Par {R}"] * 6),
]

T = {   # non-flip: idea, strengths, weaknesses.  {r0}..{r5} = parent raypaths, {W} = Parry/Hastings
 "Parry": {
  "Alphas & nums": (
   "A letter for each MIR pair and a number for its two arcs: A for the shallowcave arcs ({r0}, {r1}), B for the deepcave arcs ({r2}, {r3}), C for the vex arcs ({r4}, {r5}). 1 is the upper arc, 2 the lower, as in the odd radius plate arcs.",
   "Short and regular: the MIR pairs show in the shared letter, and the number gives the side.",
   "The letters mean nothing by themselves: A, B and C have to be learnt as shallowcave, deepcave and vex."),
  "Descriptive": (
   "Upper or lower, and the arc's shape: shallowcave and deepcave arcs are concave toward the light source, vex arcs convex (upper shallowcave Parry, {r0}; upper vex Parry, {r4}).",
   "Says what the arc looks like and on which side it lies, with no letters to learn. The shallowcave and deepcave words fit the 23° plate arcs too, which share these shapes.",
   "Longer than the letter schemes."),
  "Raypath rotation": (
   "No upper or lower: the letters follow the order in which a raypath turns around the crystal, as for the odd radius plate arcs. In the crystal's cross-section (faces 3, 4, 5, 6, 7, 8 round it), turn the raypath counterclockwise one face at a time, entry and exit faces together, starting from {r0}: {r0}, {r3}, {r5}, {r1}, {r2}, {r4}. All six combos are Parry arcs, so none is skipped.",
   "One geometric rule, the same as for the odd radius plate arcs, orders all six arcs, and the letters follow a fixed pattern: D is the MIR partner of A, E its reverse, B the MIR partner of E.",
   "Six letters that mean nothing by themselves, and the name doesn't say where the arc lies. The shallowcave and deepcave arcs get A, B, D and E, while the matching 23° plate arcs are A, B, C and D: on the plate crystal the combos in between are 20° arcs and are skipped."),
  "Orientation-raypath": (
   "The crystal orientation and the raypath, as written in ray-tracing work: Par {r0}.",
   "Exact and unambiguous, and it extends to any arc without new words.",
   "A code rather than a name: it has to be decoded, and it says nothing about where to look in the sky."),
 },
 "Hastings": {
  "Alphas & nums": (
   "As for the Parry arcs, whose raypaths the Hastings arcs repeat with a reflection off a basal face added: A for the shallowcave arcs ({r0}, {r1}), B for the deepcave arcs ({r2}, {r3}), C for the vex arcs ({r4}, {r5}). 1 is the upper arc, 2 the lower.",
   "Short and regular, and each Hastings arc has the same letter and number as its Parry arc.",
   "The letters mean nothing by themselves: A, B and C have to be learnt as shallowcave, deepcave and vex."),
  "Descriptive": (
   "Upper or lower, and the shape word of the Parry arc whose raypath it repeats (upper shallowcave Hastings, {r0}). The basal reflection leaves the ray's elevation unchanged, so upper and lower still hold.",
   "Ties each Hastings arc to its Parry arc and tells the side, with no letters to learn.",
   "The shape words come from the Parry arcs and do not describe the Hastings arcs' own shapes, though the community already uses them this way (in the traditional system, which has only four Parry and four Hastings arcs). Longer than the letter schemes."),
  "Raypath rotation": (
   "The Parry rotation order, which the Hastings arcs share, since a reflection off a basal face does not show in the crystal's cross-section: {r0}, {r3}, {r5}, {r1}, {r2}, {r4}.",
   "The same letters as the Parry arcs, from the same geometric rule: D is the MIR partner of A, E its reverse, B the MIR partner of E.",
   "Six letters that mean nothing by themselves, and the name doesn't say where the arc lies."),
  "Orientation-raypath": (
   "The crystal orientation and the raypath: Par {r0}. The code stays Par, since it names the orientation, and Hastings arcs come from Parry-oriented crystals.",
   "Exact and unambiguous, and the raypath shows the basal reflection that sets the Hastings arcs apart from the Parry arcs.",
   "A code rather than a name: it has to be decoded, and it says nothing about where to look in the sky."),
 },
}
SHARED = {
 "Successive letter MIR pairs": (
  "No upper or lower: the two arcs of each MIR pair get successive letters, the upper arc first: A and B ({r0}, {r1}), C and D ({r2}, {r3}), E and F ({r4}, {r5}). The odd radius plate arcs follow the same rule.",
  "The MIR pairing shows directly in the letters.",
  "Six letters that mean nothing by themselves, and the name doesn't say where the arc lies."),
}
INFLIP = {
 "Alphas & nums": "Holds in flip: MIR partners keep their letter and apostrophe. The number names the parent's side, not where the flip arc lies, and the reverse of flip {W} A1 is flip {W} B2, while that of {W} A1 is {W} B1.",
 "Descriptive": {"Parry": "Holds in flip for the shapes: the flip arcs are their parents mirrored, so the shape words still fit. Upper and lower name the parent arc, and reversing a flip raypath swaps them.",
                 "Hastings": "Upper and lower and the shape words name the parent arc, not the flip arc, and reversing a flip raypath swaps upper and lower."},
 "Successive letter MIR pairs": "Holds in flip: MIR partners keep successive letters and the same apostrophe.",
 "Raypath rotation": "Partly holds in flip: MIR partners keep their letter pattern and apostrophe, but the reverse relation shifts (the reverse of flip {W} A is flip {W} B), and the rotation itself has no flip counterpart.",
 "Orientation-raypath": "Holds fully in flip: the flip raypath names the arc, apostrophe pairs included, with no extra marks.",
}
# flip texts. {cK} = flip name in slot K, {rK} = its raypath, {bI} = parent name I.  Slots: 0-3 flips of A1 A2 B1 B2; 4, 5 = C1', C1''; 6, 7 = C2', C2''
LEAD = ("As in the non-flip scheme, with \"flip\" before the parent arc's name. The vex arcs split into apostrophe pairs: ' when the light reflects off "
        "the horizontal face on the other side from the parent's inclined faces, '' off the same side ({c4}, {r4}; {c5}, {r5}). "
        "The shallowcave and deepcave arcs already use a horizontal face and have one flip arc each, with no apostrophe ({c0}, {r0}).")
LEAD_H = " The basal reflection is written second; written third it gives the same arc, since the two reflections commute."
UPLO = "a flip arc is its parent mirrored through the horizon."
FT = {
 "Alphas & nums": ("MIR partners keep their letter and apostrophe ({c4}, {c6}).",
   "The number names the parent's side, not where the flip arc lies: " + UPLO + " Reversal no longer follows the parents: the reverse of {c0} is {c3}, while that of {b0} is {b2}."),
 "Descriptive": ({"Parry": "The shape words still hold: the flip arcs are their parents mirrored, so shallowcave, deepcave and vex still describe them.",
                  "Hastings": "Each flip name points straight to its parent."},
   "Upper and lower name the parent, not where the flip arc lies: " + UPLO + " Reversing a flip raypath swaps upper and lower: the reverse of {c0} is {c3}."),
 "Successive letter MIR pairs": ("Works in flip: MIR partners keep successive letters and the same apostrophe ({c4}, {c6}).",
   "Letters and apostrophes all have to be learnt."),
 "Raypath rotation": ("The letters still mark MIR partners the same way: {c0} and {c1} are MIR partners, as their parents are.",
   "The reverse relation shifts: the reverse of {c0} is {c3}, while that of {b0} is {b2}. Turning a flip raypath round the crystal does not give flip raypaths, so the rotation itself has no flip counterpart."),
 "Orientation-raypath": ("Works fully in flip: the raypath tells the two arcs of an apostrophe pair apart, with no extra marks.",
   "Still a code rather than a name, and the longer raypaths are harder to read."),
}
FLIP_RAY_IDEA = "The orientation code and the flip raypath: {c4}, {c5}. No apostrophes are needed: the reflecting face is in the raypath."

GROUPS = {
 "Parry": dict(codes=400, fcodes=420, log=["USP", "LSP", "UDP", "LDP", "UVP", "LVP"], obs=["x", "p", "p", "x", "x", "x"], fobs={"538": "?"}),
 "Hastings": dict(codes=410, fcodes=430, log=["USH", None, None, None, "UVH", None], obs=["x", None, None, None, "x", None], fobs={}),   # 315 and 418 observed; no flip Hastings arc
}

def pick(v, W): return v[W] if isinstance(v, dict) else v

def head(ws, heads):
    for c, h in enumerate(heads, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP

def legend(ws, lines):
    for r, t in enumerate(lines, 1):
        ws.cell(r, 1, t).font = B9 if r == 1 else N9
    ws.column_dimensions["A"].width = 140

STATUS = "• Observation status: x = observed, p = pending confirmation, ? = uncertain, empty = not observed."

for W, g in GROUPS.items():
    parents, flips = check(W)
    codes = [g["codes"] + i for i in range(6)]
    fcodes = [g["fcodes"] + k for k in range(8)]
    pname = lambda s, i: SCHEMES[s][2][i].format(W=W, R=parents[i])
    fname = lambda s, k: ("Par " + flips[k][2]) if SCHEMES[s][1] == "Orientation-raypath" else "flip " + pname(s, flips[k][0]) + flips[k][1]
    rsub = lambda t: re.sub(r"\{r(\d)\}", lambda m: parents[int(m.group(1))], t).replace("{W}", W)
    NS = len(SCHEMES)
    hdrs = [f"{W} - {s[0]}" for s in SCHEMES]

    # ---- the group ----
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet(f"{W} arcs"); sc = wb.create_sheet("Schemes")
    head(ws, ["code"] + hdrs + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code"])
    for i in range(6):
        r = i + 2
        ws.cell(r, 1, codes[i]).font = N9
        for s in range(NS): ws.cell(r, 2 + s, pname(s, i)).font = N9
        for k, v in enumerate([parents[i], g["obs"][i], f"{W.upper()} ARCS", f"{W} arcs", "Parry orientation", "yes", None, g["log"][i]]):
            cell = ws.cell(r, 2 + NS + k, v); cell.font = N9
            if k == 0: cell.number_format = "@"
    for k, w in enumerate([7] + [20] * NS + [9, 11, 15, 9, 11, 6, 6, 9]):
        ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
    ws.freeze_panes = "B2"
    head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers",
              "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
    for s, (h, title, _) in enumerate(SCHEMES):
        idea, good, bad = T[W].get(title) or SHARED[title]
        vals = [hdrs[s], f"{W} arcs", f"{W} arcs", None, title, rsub(idea), rsub(good), rsub(bad), rsub(pick(INFLIP[title], W)), ME]
        for k, v in enumerate(vals, 1):
            cell = sc.cell(s + 2, k, v); cell.font = N9; cell.alignment = WRAP
    for col, w in zip("ABCDEFGHIJ", (34, 13, 13, 10, 22, 60, 40, 40, 45, 16)): sc.column_dimensions[col].width = w
    lines = ["How this workbook is laid out",
             f"• One row per {W} arc (codes {codes[0]}–{codes[-1]}, placeholders until the numeric halo codes are set), one column per naming scheme, then the facts. \"Log code\" is the arc's code in the Display Log.",
             "• Schemes: one row per name column, with the idea, strengths, weaknesses and how the scheme holds up in flip.", *HIER, STATUS,
             "• The Raypath column is formatted as text."]
    if W == "Hastings":
        lines.insert(2, "• A Hastings raypath is the Parry raypath with an internal reflection off basal face 1 added (35 → 315). Face 2 would give the same arcs: the crystal's mirror plane across the c-axis swaps the two basal faces.")
    legend(lg, lines)
    wb.save(OUTDIR + f"halo_names_{W.lower()}_arcs.xlsx")

    # ---- the flip group ----
    fw = Workbook(); fl = fw.active; fl.title = "How to fill in"
    fs = fw.create_sheet(f"Flip {W} arcs"); fsc = fw.create_sheet("Schemes")
    head(fs, ["code"] + ["Flip " + h for h in hdrs] + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Flip of", "Apostrophe"])
    for k, (pi, ap, rp) in enumerate(flips):
        r = k + 2
        fs.cell(r, 1, fcodes[k]).font = N9
        for s in range(NS): fs.cell(r, 2 + s, fname(s, k)).font = N9
        for j, v in enumerate([rp, g["fobs"].get(rp), f"FLIP {W.upper()} ARCS", f"flip {W} arcs", "Parry orientation", "yes", None, codes[pi], ap or None]):
            cell = fs.cell(r, 2 + NS + j, v); cell.font = N9
            if j == 0: cell.number_format = "@"
    for k, w in enumerate([7] + [22] * NS + [9, 11, 18, 9, 11, 6, 6, 8, 10]):
        fs.column_dimensions[fs.cell(1, k + 1).column_letter].width = w
    fs.freeze_panes = "B2"
    head(fsc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the non-flip scheme it inherits from)",
               "Title shown to readers", "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"])
    def fsub(t, s):
        t = re.sub(r"\{r(\d)\}", lambda m: flips[int(m.group(1))][2], t)
        t = re.sub(r"\{b(\d)\}", lambda m: pname(s, int(m.group(1))), t)
        return re.sub(r"\{c(\d)\}", lambda m: fname(s, int(m.group(1))), t)
    for s, (h, title, _) in enumerate(SCHEMES):
        good, bad = FT[title]
        idea = FLIP_RAY_IDEA if title == "Orientation-raypath" else LEAD + (LEAD_H if W == "Hastings" else "")
        vals = ["Flip " + hdrs[s], f"Flip {W} arcs", f"{W} arcs", hdrs[s], title, fsub(idea, s), fsub(pick(good, W), s), fsub(bad, s), ME]
        for j, v in enumerate(vals, 1):
            cell = fsc.cell(s + 2, j, v); cell.font = N9; cell.alignment = WRAP
    for col, w in zip("ABCDEFGHI", (38, 15, 13, 34, 22, 70, 45, 55, 16)): fsc.column_dimensions[col].width = w
    flines = ["How this workbook is laid out",
              f"• Made from the {W} table (halo_names_{W.lower()}_arcs.xlsx): change names there, and the flip names are made again from it.",
              f"• One row per flip {W} arc, codes {fcodes[0]}–{fcodes[-1]} (placeholders). \"Flip of\" gives the parent's code; \"Apostrophe\" tells the two arcs of an apostrophe pair apart "
              "(' = reflection off the horizontal face on the other side from the parent's inclined faces, '' = off the same side; horizontal faces are 3 and 6). "
              "Only the vex arcs split; the shallowcave and deepcave arcs have one flip arc each.",
              "• Each name is \"flip\" + the parent's name in the same scheme + the apostrophe; Orientation-raypath gives the flip raypath itself.", *HIER, STATUS,
              "• The Raypath column is formatted as text."]
    if W == "Hastings":
        flines.insert(3, "• The basal reflection is written second in the raypath (364 → 3164); written third it gives the same arc, since the two reflections commute.")
    legend(fl, flines)
    fw.save(OUTDIR + f"halo_names_flip_{W.lower()}_arcs.xlsx")
print("built")
