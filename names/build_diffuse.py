"""Diffuse arcs (column orientation) and diffuse halos (random orientation): rear (two mirrors at right angles, like 3_)
and front (one mirror, like 3) members of each raypath type A-E and plain, plus the spots where they cross."""
import sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from hierarchy_text import STATUS, HIER

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
OUT = "/home/claude/names/"

TYPES = ["A", "B", "C", "D", "E", "plain"]
RP = {("rear", "A"): "315673", ("rear", "B"): "3157", ("rear", "C"): "3145", ("rear", "D"): "1231", ("rear", "E"): "3163", ("rear", "plain"): "3_",
      ("front", "A"): "35673", ("front", "B"): "357", ("front", "C"): "345", ("front", "D"): "132", ("front", "E"): "363", ("front", "plain"): "3"}
RP_RANDOM = {("front", "D"): "132,316", ("front", "E"): "363,121", ("front", "plain"): "3,1"}   # random orientation: look-alike raypaths share a halo
EXTRA = {}
OBS = {("col", "rear", "A"), ("col", "rear", "B"), ("col", "front", "B"), ("col", "front", "D")}
LOG = {("col", "rear", "A"): "DAG", ("col", "rear", "B"): "DAT", ("col", "front", "A"): "DAFH", ("col", "front", "B"): "DBFH", ("col", "front", "D"): "DDFH"}
ALIAS = {
 ("col", "rear", "A"): "Greenler arc; diffuse-A arc; diffuse A arc", ("col", "rear", "B"): "Tränkle arc; Trankle arc; diffuse-B arc; diffuse B arc",
 ("col", "rear", "C"): "diffuse-C arc; diffuse C arc", ("col", "rear", "D"): "diffuse-D arc; diffuse D arc", ("col", "rear", "E"): "diffuse-E arc; diffuse E arc",
 ("col", "front", "A"): "diffuse-A fliphelion; diffuse A contrasun; diffuse c-helic arc; Greenler contrasun",
 ("col", "front", "B"): "87° arc; 87° diffuse arc; 87° blue arc; diffuse-B fliphelion; diffuse B contrasun; Tränkle contrasun",
 ("col", "front", "C"): "diffuse C contrasun", ("col", "front", "D"): "116° arc; 116° diffuse arc; diffuse-D fliphelion; diffuse D contrasun",
 ("col", "front", "E"): "diffuse E contrasun", ("col", "front", "plain"): "plain diffuse fliphelion; plain diffuse contrasun",
 ("ran", "rear", "A"): "counteranthelion; diffuse counteranthelic halo", ("ran", "front", "B"): "87° cloud", ("ran", "front", "D"): "116° cloud",
}
SPOTS = {  # (orientation, half): [(point, log code, aliases)]
 ("col", "rear"): [("anthelion", "DAA", "diffuse arc anthelion"), ("flipanthelion", "FA", "flipanthelion; counteranthelion")],
 ("col", "front"): [("fliphelion", "PDFL", "like3 spot; plain diffuse fliphelion")],
 ("ran", "rear"): [("flipanthelion", "DFAH", "flipanthelion; counteranthelion; diffuse flipanthelic halo")],
 ("ran", "front"): [],
}
NOUN = {"col": "diffuse arc", "ran": "diffuse halo"}
ORI = {"col": "Column orientation", "ran": "Random orientation"}
SCHEMES = ["Hemisphere & letter", "Orientation-raypath"]
HDR = ["Diffuse - rear-front,letter", "Diffuse - orientation,raypath"]

rows = []   # (names, raypath, obs, family, orientation, log, alias)
for o in ("col", "ran"):
    for half in ("rear", "front"):
        fam = f"{half} {NOUN[o]}s"
        for t, rpx in [(t, None) for t in TYPES[:-1]] + EXTRA.get((o, half), []) + [("plain", None)]:
            rp = rpx or (RP_RANDOM.get((half, t), RP[(half, t)]) if o == "ran" else RP[(half, t)])
            nm = f"plain {half} {NOUN[o]}" if t == "plain" else f"{half} {NOUN[o]} {t}"
            rows.append(([nm, f"{o} {rp.split(',')[0]}"], rp, "x" if (o, half, t) in OBS else None, fam, ORI[o], LOG.get((o, half, t)), ALIAS.get((o, half, t))))
        like = "like3_" if half == "rear" else "like3"
        members = ",".join(RP[(half, t)] for t in TYPES)
        for point, log, alias in SPOTS[(o, half)]:
            rows.append(([f"{half} {NOUN[o]} {point}", f"{o} {like} {point}"], members, "x", fam, ORI[o], log, alias))
# checks: names unique; every rear raypath carries a basal-prism corner, every front one adds up to a single mirror (checked in the 2D/axis algebra below)
assert len({r[0][0] for r in rows}) == len(rows) and len({r[0][1] for r in rows}) == len(rows)
import numpy as np
def Rn(v): v = np.asarray(v, float); v /= np.linalg.norm(v); return np.eye(3) - 2 * np.outer(v, v)
def N(f):   # column crystal frame: c-axis = z here; prism k at (k-3)*60°
    if f == "1": return np.array([0, 0, 1.0])
    if f == "2": return np.array([0, 0, -1.0])
    a = np.radians((int(f) - 3) * 60); return np.array([np.cos(a), np.sin(a), 0])
for (half, t), rp in list(RP.items()) + [(("basal", "F"), "316"), (("basal", "G"), "121")]:
    if "_" in rp or len(rp) == 1: continue
    G = np.eye(3)
    for f in rp[1:-1]: G = Rn(N(f)) @ G
    assert np.allclose(G @ N(rp[0]), -N(rp[-1])), rp                       # entry and exit refraction cancel
    det, tr = round(np.linalg.det(G)), round(np.trace(G), 6)
    if half == "front": assert det == -1 and abs(tr - 1) < 1e-6 and abs(np.linalg.eigh((np.eye(3) - G) / 2)[1][:, -1][2]) < 1e-6, rp   # a single prism mirror
    elif half == "basal": assert det == -1 and abs(tr - 1) < 1e-6 and abs(abs(np.linalg.eigh((np.eye(3) - G) / 2)[1][:, -1][2]) - 1) < 1e-6, rp   # a single basal mirror
    else: assert det == 1 and abs(tr + 1) < 1e-6, rp                          # half-turn: two mirrors at right angles

TEXT = {
 "Hemisphere & letter": (
  "Rear or front, then the letter of the raypath type. Rear: the reflections add up to two mirrors at right angles, a basal and a prism face, which turn the light half-way round their common edge, so the arcs cross at the anthelic and flipanthelic points (rear diffuse arc B, 3157, the Tränkle arc). "
  "Front: they add up to a single mirror, so the arcs cross at the helic and fliphelic points (front diffuse arc B, 357, the 87° arc). The letter is shared by the rear and front members and by both orientations: A 315673 and 35673, B 3157 and 357, C 3145 and 345, D 1231 and 132, E 3163 and 363; plain = the unshaded external reflections 3_ and 3. "
  "The spots are named after their family: rear diffuse arc anthelion and flipanthelion, front diffuse arc fliphelion. The random-orientation counterparts, the Diffuse halos group, follow this scheme with halo for arc.",
  "One system for all the arcs: rear and front say which half of the sky to look in, the letter ties each arc to its counterpart and to the random-orientation halo of the same type, and A and B keep Greenler and Tränkle's letters. Rear and front echo Tape and Können's hemispheres.",
  "Letters to learn beyond A and B, and long names for the spots. The historical names (Greenler arc, Tränkle arc, 87° arc, 116° arc) are left to search."),
 "Orientation-raypath": (
  "The orientation code and the raypath: col 3157; the plain ones col 3_ and col 3. The spots take the type of raypath that makes them: col like3_ anthelion, col like3 fliphelion.",
  "Exact, and the raypath shows the type at once: a basal reflection beside a prism reflection for the rear ones.",
  "A code rather than a name."),
}
NOFLIP = "No flip arcs: each front arc already runs through both the helic and fliphelic points, each rear arc through both the anthelic and flipanthelic points."


COMMON = [
 "• Three kinds of raypath: the reflections add up to two mirrors at right angles, a basal and a prism face (rear, like 3_: the light turns half-way round their common edge); to a single prism mirror (front, like 3); or to a single basal mirror (like 1: 316, 121). "
 "Each corner raypath splits into a prism-mirror half and a basal-mirror half: 315673 → 35673 and 316, 3157 → 357 and 316, 3145 → 345 and 316, 1231 → 132 and 121, 3163 → 363 and 316, 3_ → 3 and 1. The front A–E are the prism-mirror halves.",
 "• The spots are where a family's features cross or centre. Observers treat them as halo forms of their own, so each is a row of its own in its family, named after the family; which raypath made a spot can't be told, so spots have no letter and list all the family's raypaths.",
 "• Search aliases: historical and earlier names that a site search should understand; they are not a naming scheme. Log code: the display log's current code, kept only to map the existing log records to the new h codes when those are set.",
]
def build(group, oris, fname, tab, first_code, derived):
    rr_ = [r for r in rows if (r[4] == ORI["col"]) == ("col" in oris)]
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet(tab); sc = wb.create_sheet("Schemes")
    heads = ["code"] + [("" if not derived else "") + h for h in HDR] + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code", "Search aliases (historical names)"]
    for c, h in enumerate(heads, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
    for k, (names, rp, obs, fam, ori, log, alias) in enumerate(rr_):
        vals = [first_code + k, *names, rp, obs, group.upper(), fam, ori, "yes", None, log, alias]
        for j, v in enumerate(vals):
            cell = ws.cell(k + 2, j + 1, v); cell.font = N9
            if heads[j] == "Raypath": cell.number_format = "@"
    for k, w in enumerate([7, 32, 28, 34, 11, 16, 20, 20, 6, 6, 8, 55]):
        ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
    ws.freeze_panes = "B2"
    if not derived:
        for c, h in enumerate(["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"], 1):
            cell = sc.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
        for s_, nm in enumerate(SCHEMES):
            for j, v in enumerate([HDR[s_], group, None, None, nm, *TEXT[nm], NOFLIP, ME], 1):
                cell = sc.cell(s_ + 2, j, v); cell.font = N9; cell.alignment = WRAP
        widths = (30, 14, 8, 8, 20, 80, 45, 40, 35, 16)
    else:
        DT = {"Hemisphere & letter": ("Follows the diffuse arcs: the same rear and front, the same letters, with halo for arc. Rear diffuse halos centre on the antisolar (flipanthelic) point, front diffuse halos on the light source. Front D lists 132 and 316, front E 363 and 121, the plain front halo 3 and 1: raypaths of the same shape look alike in random orientation, whichever face plays which part.",
                                      "A halo and the column arc of the same raypath type share their words and letter (front diffuse arc B, front diffuse halo B: both 357).",
                                      "Front D and E each gather two raypaths, so a letter here groups look-alike raypaths rather than one raypath: rear D's halves are 132 and 121, front D is 132 and 316."),
              "Orientation-raypath": ("ran in place of col: ran 3157, ran like3_ flipanthelion. Where a halo has two raypaths the name gives the first (ran 132); both are in the Raypath column.",
                                      "Exact.", "\"ran\" is a new orientation code; the name shows only the first of two raypaths.")}
        for c, h in enumerate(["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the diffuse arcs scheme it follows)", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "Proposed by"], 1):
            cell = sc.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
        for s_, nm in enumerate(SCHEMES):
            for j, v in enumerate([HDR[s_], group, None, HDR[s_] + " (Diffuse arcs)", nm, *DT[nm], ME], 1):
                cell = sc.cell(s_ + 2, j, v); cell.font = N9; cell.alignment = WRAP
        widths = (30, 14, 8, 30, 20, 80, 45, 45, 16)
    for col, w in zip("ABCDEFGHIJ", widths): sc.column_dimensions[col].width = w
    if not derived:
        lines = ["How this workbook is laid out",
          f"• Group: Diffuse arcs (column orientation), codes {first_code}–{first_code + len(rr_) - 1} (placeholders). Two families: rear diffuse arcs and front diffuse arcs, each with the types A–E, plain and its spots. The random-orientation counterparts are the Diffuse halos group, which follows this group's scheme.",
          COMMON[0],
          "• Rear diffuse arcs cross at the anthelic and flipanthelic points, front diffuse arcs at the helic and fliphelic points. The basal-mirror raypaths (316, 121, 1) make the column parhelic circle in column orientation, not diffuse arcs, so they are not here.",
          COMMON[1] + " Spots here: rear diffuse arc anthelion and flipanthelion; front diffuse arc fliphelion (the like 3 spot, kept for displays with columns only). The helic point is the light source itself, so it has no spot.",
          "• The plain rear diffuse arc (3_) needs an external right-angle structure: convex crystals have none, but imperfect crystals can.",
          COMMON[2],
          "• Observation status: rear diffuse arcs A and B (Greenler, Tränkle), front diffuse arcs B and D (357, 132), and the spots as halo forms. Blue edges are left out.",
          *HIER, STATUS, "• The Raypath column is formatted as text."]
    else:
        lines = ["How this workbook is laid out",
          f"• Group: Diffuse halos (random orientation), codes {first_code}–{first_code + len(rr_) - 1} (placeholders). Two families: rear diffuse halos and front diffuse halos, with the types A–E and plain, and the rear halos' flipanthelion. Names follow the scheme chosen for the Diffuse arcs group (a choice tree): halo for arc, same rear/front and letters.",
          COMMON[0],
          "• In random orientation the features are symmetric about the line from the light source to the antisolar point: the rear halos centre on the antisolar (flipanthelic) point, the front halos on the light source. Raypaths of the same shape look alike whichever face plays which part, so front D is 132 and 316 (in, off a face at right angles to the entry, out through the face parallel to it), front E is 363 and 121 (off the face parallel to the entry, out where they came in) and the plain front halo is 3 and 1.",
          COMMON[1] + " Spot here: rear diffuse halo flipanthelion. The front halos centre on the light source itself, so they have none.",
          COMMON[2],
          "• Observation status: only the flipanthelion is marked, as a halo form. Blue edges are left out.",
          *HIER, STATUS, "• The Raypath column is formatted as text."]
    for r_, t in enumerate(lines, 1): lg.cell(r_, 1, t).font = B9 if r_ == 1 else N9
    lg.column_dimensions["A"].width = 140
    wb.save(OUT + fname)
    return len(rr_)
n1 = build("Diffuse arcs", ("col",), "halo_names_diffuse_arcs.xlsx", "Diffuse arcs", 790, False)
n2 = build("Diffuse halos", ("ran",), "halo_names_diffuse_halos.xlsx", "Diffuse halos", 790 + n1, True)
print("arcs", n1, "halos", n2)
