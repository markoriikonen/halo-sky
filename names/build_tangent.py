"""Tangent and Wegener arcs (column orientation): the 22° tangent arc, the two rotated tangent arcs, the Wegener arc with its anthelion,
and the two rotated Wegener arcs. Three schemes (classic names, column refraction point names, orientation-raypath); the reader's
options set the tangent arc form, the Wegener form and the labels of the rotated arcs."""
import sys, json
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS, HIER

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/"
GROUP = "TANGENT AND WEGENER ARCS"
SELF = json.load(open(OUT + "tangent_selfcross.json"))      # filled from the self-cross check (any convex cross-section)

# rows: key, kind (tan / rtan / weg / wspot / rweg), rotation unit (rb = 3457 unit, br = 3653 unit), raypaths (general last), obs, log, rare, aliases
ROWS = [
 ("tan", "tan", None, "35", "x", "TA", None, "upper tangent arc; lower tangent arc; circumscribed halo; tangent arcs; tanarc"),
 ("rtan_rb", "rtan", "rb", "3457,3567,3537,3575,3647", None, None, "yes", "rotated tangent arc; rotated 22° tangent arc A"),
 ("rtan_br", "rtan", "br", "3653,3563,3573", None, None, "yes", "rotated tangent arc; rotated 22° tangent arc B"),
 ("weg", "weg", None, "315", "x", "W", "yes", "Wegener anthelic arc; Wegener arc; Wegener"),
 ("wspot", "wspot", None, "315", "x", "WA", "yes", "Wegener anthelion; anthelion"),
 ("rweg_rb", "rweg", "rb", "31457,31567,31537,31575,31647", None, None, "yes", "rotated Wegener arc; rotated Wegener anthelic arc A"),
 ("rweg_br", "rweg", "br", "31653,31563,31573", None, None, "yes", "rotated Wegener arc; rotated Wegener anthelic arc B"),
]
NUM = {"rb": "142°", "br": "98°"}
# options: index 0 is the default
OPT = {
 "T": [("22° tangent arc", ("22° tangent arc", "tangent arc")), ("tangent arc", ("tangent arc", "tangent arc")),
       ("tanarc", ("tanarc", "tanarc")), ("22° column arc", ("22° column arc", "column arc"))],
 "W": [("Wegener anthelic arc", "Wegener anthelic arc"), ("Wegener arc", "Wegener arc"), ("Wegener", "Wegener")],
 "L": [("A / B", {"rb": "A", "br": "B"}), ("B / A (swapped)", {"rb": "B", "br": "A"}), ("1 / 2", {"rb": "1", "br": "2"}),
       ("rb / br", {"rb": "rb", "br": "br"}), ("142° / 98°", None)],
}
def plural(n): return n + "s" if n.endswith("arc") else n + " arcs"

def names(kind, unit, t=0, w=0, l=0):
    """(classic name, column refraction name, family heading classic, family heading refraction) for one halo and one set of options"""
    T, T0 = OPT["T"][t][1]; W = OPT["W"][w][1]; L = OPT["L"][l][1]
    num = L is None
    lab = None if unit is None else (NUM[unit] if num else L[unit])
    n22 = "22° " if num else ""
    if kind == "tan":
        return T, f"{n22}column refraction fliphelic arc", None, None
    if kind == "rtan":
        c = f"{lab} {T0}" if num else f"rotated {T} {lab}"
        r = f"{lab} column refraction fliphelic arc" if num else f"rotated column refraction fliphelic arc {lab}"
        return c, r, f"rotated {plural(T0 if num else T)}", "rotated column refraction fliphelic arcs"
    if kind == "weg":
        return W, f"{n22}column refraction anthelic arc", W, f"{n22}column refraction anthelic arc"
    if kind == "wspot":
        return "Wegener anthelion", f"{n22}column refraction anthelion", W, f"{n22}column refraction anthelic arc"
    if kind == "rweg":
        c = f"{lab} {W}" if num else f"rotated {W} {lab}"
        r = f"{lab} column refraction anthelic arc" if num else f"rotated column refraction anthelic arc {lab}"
        return c, r, f"rotated {plural(W)}", "rotated column refraction anthelic arcs"

def rp_name(kind, rps):
    gen = rps.split(",")[-1]
    if kind == "wspot": return "col 315 anthelion"
    return f"col {gen}" if kind in ("tan", "weg") else f"col like{gen}"

HDR = ["Tangent & Wegener - tangent,Wegener,label", "Tangent & Wegener - column refraction point", "Tangent & Wegener - orientation,raypath"]
SCHEMES = [
 (HDR[0], "Tangent & Wegener", None,
  "The established names: 22° tangent arc (35) and Wegener anthelic arc (315), with the Wegener anthelion where the Wegener arc self-crosses. "
  "The rotated arcs, made by two extra prism reflections that turn the light by 120°, take the name with \"rotated\" and a label: rotated 22° tangent arc A (3457 unit), rotated 22° tangent arc B (3653 unit). "
  "The reader picks the tangent arc form, the Wegener form and the labels (Options tab); with the 142° / 98° labels the number replaces \"rotated\": 142° tangent arc, 98° Wegener anthelic arc.",
  "Keeps the names observers use, and the rotated arcs stay tied to their mother arcs. The labels can be chosen to match the rotated Parry and Hastings arcs (1 / 2, rb / br) or to describe the arcs (142° / 98°).",
  "\"Tangent\" and \"Wegener\" say nothing of what the arcs are or where they lie, and a person's name carries on into the rotated arcs."),
 (HDR[1], "Column refraction", None,
  "Each arc is named after the kaleidoscopic point it self-crosses at. All the tangent-type arcs (prism faces only) self-cross at the fliphelic point; all the Wegener-type arcs (one basal reflection) at the anthelic point. "
  "So the tangent arc is the 22° column refraction fliphelic arc and the Wegener arc the 22° column refraction anthelic arc; the rotated arcs take their labels: 142° and 98° column refraction fliphelic arcs, "
  "or rotated column refraction fliphelic arc A and B. With letter labels the 22° is dropped. The Wegener anthelion is the column refraction anthelion.",
  "Says what the arcs are: refraction counterparts of the kaleidoscopic helic arcs, crossing their point exactly. One rule names tangent and Wegener arcs alike, and the fliphelic/anthelic word tells the two kinds apart.",
  "Long. An arc self-crosses at its point only within a range of light elevations (the tangent arc 11–23°). The rotated Wegener arc rb also self-crosses at the flipanthelic point, over a wider range than at the anthelic point. "
  "For the Wegener arcs the number names the refraction unit they share with the tangent arcs; the Wegener arcs themselves don't lie 22°, 142° or 98° from the light source."),
 (HDR[2], "Orientation-raypath", None,
  "The orientation code and the raypath: col 35, col 315. The rotated arcs take their general raypath, the one that draws the whole arc, written with \"like\": col like3647, col like3573, col like31647, col like31573. All raypaths are in the Raypath column.",
  "Exact, short, and the same form as the rotated Parry and Hastings arcs (Par like3647).",
  "A code rather than a name, and the partial raypaths are left out."),
]
NOFLIP = "No flip arcs in column orientation: the crystal turns freely about its horizontal c-axis, so no face stays horizontal."
OPTS = [
 ("Tangent arc form", [
   ("22° tangent arc", "The full name.", "Established, and ties the arc to the 22° halo.", "Long."),
   ("tangent arc", "22° dropped, as is usual: the 22° tangent arc is the tangent arc.", "Short, and how observers speak.", "The odd radius tangent arcs (9° tangent arc…) make the bare word less clear."),
   ("tanarc", "One word, as in Tape's Streetlight Halos; the display log uses it.", "The shortest, and matches supralatarc and infralatarc.", "Unfamiliar to most readers."),
   ("22° column arc", "The term of the odd radius column arcs, where column arc names the orientation as plate arc does. If the reader picks \"column arc\" there, this form follows.", "One word set for all column orientation arcs: 9° column arc, 22° column arc.", "Not in use for the 22° arc.")]),
 ("Wegener form", [
   ("Wegener anthelic arc", "The full name.", "Says that the arc lies on the anthelic side.", "Long."),
   ("Wegener arc", "\"anthelic\" dropped.", "Shorter, and common.", "Says nothing of where the arc lies."),
   ("Wegener", "The name alone, as in the display log.", "The shortest.", "A name, not a word for an arc.")]),
 ("Labels of the rotated arcs", [
   ("A / B", "A for the arc of the 3457 unit (general raypath 3647), B for the 3653 unit (3573).", "Short, and as first proposed.", "Letters to learn."),
   ("B / A (swapped)", "The other way round: A for the 3653 unit, B for the 3457 unit. A is then the arc nearer the light source: it never gets farther than 98° from it.", "Letters in order outward from the light source.", "Letters to learn, and the opposite of the rotated Parry arcs, where a (rb) is the 3457 unit."),
   ("1 / 2", "1 for the 3457 unit, 2 for the 3653 unit, as in the rotated Parry and Hastings arcs (rotated Parry A1, A2).", "The same digits as the rotated Parry and Hastings arcs, which come from the same raypath units.", "Digits to learn."),
   ("rb / br", "rb for the arc rotated to the mother arc's red-blue side (3457 unit), br for the blue-red side (3653 unit), as in the rotated Parry and Hastings arcs.", "Says where the arc lies relative to its mother, and matches the rotated Parry and Hastings arcs.", "Two letters that read as an abbreviation."),
   ("142° / 98°", "With the crystal broadside to the light source, the arcs cross the solar vertical 141.84° and 98.16° from it, at every light elevation, just as the tangent arc touches the 22° halo there (21.84°). The number replaces \"rotated\": 142° tangent arc, 98° tangent arc.",
    "Describes the arcs, and ties them to the 142° and 98° parhelia of plate crystals.", "For the rotated Wegener arcs the number names the refraction unit only.")]),
]

wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
ws = wb.create_sheet("Tangent and Wegener arcs"); sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); pv = wb.create_sheet("Preview")
heads = ["code"] + HDR + ["Raypath", "Self-crosses at", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code", "Search aliases"]
for c, h in enumerate(heads, 1):
    cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for k, (key, kind, unit, rps, obs, log, rare, alias) in enumerate(ROWS):
    cl, rf, fam, _ = names(kind, unit)
    vals = [840 + k, cl, rf, rp_name(kind, rps), rps, SELF[key], obs, GROUP, fam or cl, "Column orientation", rare, None, log, alias]
    for j, v in enumerate(vals):
        cell = ws.cell(k + 2, j + 1, v); cell.font = N9; cell.alignment = WRAP
        if heads[j] == "Raypath": cell.number_format = "@"
for k, w in enumerate([7, 30, 34, 18, 26, 40, 11, 24, 26, 18, 6, 6, 8, 40]):
    ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
ws.freeze_panes = "B2"

for c, h in enumerate(["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"], 1):
    cell = sc.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for s, (hdr, title, term, idea, good, bad) in enumerate(SCHEMES):
    for j, v in enumerate([hdr, "Tangent and Wegener arcs", "tangent arcs" if s < 2 else None, None, title, idea, good, bad, NOFLIP, ME], 1):
        cell = sc.cell(s + 2, j, v); cell.font = N9; cell.alignment = WRAP
for col, w in zip("ABCDEFGHIJ", (36, 16, 10, 8, 18, 80, 44, 50, 30, 16)): sc.column_dimensions[col].width = w

for c, h in enumerate(["Choice", "Option", "Idea", "Strengths", "Weaknesses", "Proposed by"], 1):
    cell = op.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
r = 2
for ch, opts in OPTS:
    for o in opts:
        for j, v in enumerate([ch, *o, ME], 1):
            cell = op.cell(r, j, v); cell.font = N9; cell.alignment = WRAP
        r += 1
for col, w in zip("ABCDEF", (22, 20, 64, 40, 40, 16)): op.column_dimensions[col].width = w

# Preview: each option varied from the defaults, for both name schemes
combos = [("labels", 0, 0, l) for l in range(5)] + [("tangent form", t, 0, 0) for t in range(1, 4)] + [("Wegener form", 0, w, 0) for w in range(1, 3)]
pcols = []
for what, t, w, l in combos:
    tag = {"labels": OPT["L"][l][0], "tangent form": OPT["T"][t][0], "Wegener form": OPT["W"][w][0]}[what]
    pcols.append((f"Tangent & Wegener · {tag}", 0, t, w, l))
for l in range(5):
    pcols.append((f"Column refraction · {OPT['L'][l][0]}", 1, 0, 0, l))
pv.cell(1, 1, "code").font = B9
for j, (lab, which, t, w, l) in enumerate(pcols):
    cell = pv.cell(1, 2 + j, lab); cell.font = B9; cell.alignment = WRAP
for k, (key, kind, unit, rps, obs, log, rare, alias) in enumerate(ROWS):
    pv.cell(k + 2, 1, 840 + k).font = N9
    for j, (lab, which, t, w, l) in enumerate(pcols):
        pv.cell(k + 2, 2 + j, names(kind, unit, t, w, l)[which]).font = N9
fr = len(ROWS) + 3
pv.cell(fr, 1, "Family headings").font = B9
for i, (kind, unit) in enumerate([("rtan", "rb"), ("weg", None), ("rweg", "rb")]):
    for j, (lab, which, t, w, l) in enumerate(pcols):
        pv.cell(fr + 1 + i, 2 + j, names(kind, unit, t, w, l)[2 + which]).font = N9
for c in range(1, len(pcols) + 2):
    pv.column_dimensions[pv.cell(1, c).column_letter].width = 7 if c == 1 else 30
    for rr in range(1, fr + 4): pv.cell(rr, c).fill = GREY
pv.freeze_panes = "B2"

lines = ["How this workbook is laid out",
 f"• Group: {GROUP.lower()} (column orientation), codes 840–846 (placeholders). Four families: the 22° tangent arc (a single halo, no heading), the rotated tangent arcs, the Wegener arc with its anthelion, and the rotated Wegener arcs. Family headings follow the reader's choices.",
 "• Three schemes (Schemes tab). Tangent & Wegener and Column refraction are stored as the default names (22° tangent arc, Wegener anthelic arc, labels A / B); the reader's options (Options tab) set the tangent arc form, the Wegener form and the labels of the rotated arcs. Preview shows each option varied from the defaults, generated: look, don't edit.",
 "• The term follows the odd radius column arcs: a reader who picks \"column arc\" there gets the 22° column arc form here, and \"tangent arc\" gives the tangent arc forms (22° tangent arc, tangent arc, tanarc).",
 "• The two rotated arcs of each kind come from two raypath units, the same as for the rotated Parry and Hastings arcs: the 3457 unit (general raypath 3647; rotated Parry A1, rb) and the 3653 unit (general raypath 3573; rotated Parry A2, br). "
 "The Raypath column lists every raypath, the general one last. A rotated Wegener raypath is the tangent one with basal face 1 written second (3647 → 31647).",
 "• Self-crosses at: the kaleidoscopic point the arc passes through and the light elevations where its light reaches the point, for crystals of any convex cross-section with the hexagon's face directions (regular hexagons give narrower ranges). "
 "Tangent-type arcs can only self-cross at the helic or fliphelic point, Wegener-type arcs only at the anthelic or flipanthelic point, because all the light from one crystal azimuth lies on a circle through those two points. "
 "The rotated tangent arc 3653 unit also runs into the helic point up to 29.2°, but its two ends just meet there as the light fades to nothing (grazing exit): a pseudo-crossing, not a self-crossing.",
 "• Observation status: the tangent arc, the Wegener arc and the Wegener anthelion are in the display log (TA, W, WA); the rotated arcs are left unmarked.",
 *HIER, STATUS, "• The Raypath column is formatted as text."]
for rr, t in enumerate(lines, 1):
    cell = lg.cell(rr, 1, t); cell.font = B9 if rr == 1 else N9; cell.alignment = WRAP
lg.column_dimensions["A"].width = 140
wb.save(OUT + "halo_names_tangent_wegener_arcs.xlsx")
for k, (key, kind, unit, rps, obs, log, rare, alias) in enumerate(ROWS):
    print(840 + k, " | ".join(names(kind, unit)[:2]), "|", rp_name(kind, rps), "|", SELF[key])
