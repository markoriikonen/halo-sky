"""Branched-plate parhelia: halos of one crystal that the light meets twice (leaves one branch and enters the next). Single scattering, direct light.
Positions from exact ray geometry, brightness from tools/branched_plate_sim.c."""
import sys, math
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS

ME, CL = "Marko Riikonen", "Claude (for Marko to judge)"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top"); GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/halo_names_branched_plates.xlsx"
D = math.pi / 180
def neff(h, n): return math.sqrt(n * n - math.sin(h * D) ** 2) / math.cos(h * D)
def wedge(i, m):
    r = 60 - math.asin(math.sin(i * D) / m) / D; s = m * math.sin(r * D)
    return None if abs(s) > 1 else math.asin(s) / D            # exit angle; deviation = i + exit - 60
def az2(h, n, turn):
    """least azimuth of two 60° wedges of one crystal; turn = how much the second wedge is turned (0 or 60°)"""
    m, best = neff(h, n), 999
    for k in range(1, 90000):
        i = k / 1000; e = wedge(i, m)
        if e is None: continue
        d = i + e - 60; i2 = i - d + turn                       # the ray turns towards the base of the prism, so the incidence on the next like face drops by d
        if not 0 < i2 < 90: continue
        e2 = wedge(i2, m)
        if e2 is not None: best = min(best, d + i2 + e2 - 60)
    return None if best > 900 else best
def dist(h, az): return math.acos(math.sin(h * D) ** 2 + math.cos(h * D) ** 2 * math.cos(az * D)) / D

# code, distance name, letter, code name, raypaths, flip raypaths, position function, max sun, status, log, note
H = [
 (930, "46° parhelion", "A", "pla 35|35", "35|35", "325|35,35|325", lambda h, n: az2(h, n, 0), "?", "46PH", "The same 60° wedge twice. Coloured. Uncertain: Marko has probably seen it in a spotlight display in Rovaniemi, but no crystal sample was taken, and this halo needs one as proof. A halo of the sun near the horizon: the light leaving the first branch goes down and has to hit the next one. In the simulation it is gone above sun 5–8° for thin plates (height to diameter 0.01) and above 12–16° for thicker ones (0.03)."),
 (931, "49° parhelion", "B", "pla 35|46", "35|46", "325|46,35|426", lambda h, n: az2(h, n, 60), None, None, "The second wedge is turned by 60°. Coloured. Not observed. Depends on the depth of the notch between the branches: it is missing with shallow notches (0.05 of the radius) between broad branches, 2–4 times fainter than the 46° parhelion with deeper ones, and as bright as it with slender branches and notches of 0.1–0.2."),
]
SCH = [("Branched plates - distance", "Distance", "Named after the least distance from the sun, as the 22° parhelion is: 46° and 49° (inner edge at sun elevation 0°, n = 1.31).",
        "Fits the 22°, 98°, 120° and 142° parhelia, and 46° is the name in use.", "46° is easily taken for the 44° parhelion of two crystals, or tied to the 46° halo, with which it has nothing to do. And with the sun above about 28° the 49° parhelion is the inner one.", ME),
       ("Branched plates - ABCD", "Letters", "Letters in order of brightness, with the word branch: branch parhelion A and B.", "Short, and says at once that the crystal is branched.", "The letters say nothing about the place.", CL),
       ("Branched plates - orientation,raypath", "Orientation-raypath", "The raypath with | where the light leaves one branch and enters the next: pla 35|35.", "Exact. The | tells one crystal from two crystals (pla 35–pla 35, the 44° parhelion).", "A code.", CL)]
WORD = [("without \"branch\"", "46° parhelion", "As the other parhelia.", "Short.", "Does not tell that the crystal is branched.", ME), ("with \"branch\"", "46° branch parhelion", "The word before parhelion.", "Keeps it apart from the 44° parhelion.", "Longer.", CL)]
SAME = [("35|36, 36|46", "22° parhelion", "The light only passes straight through a second branch."), ("345|36|456 and others", "120° parhelion", "Two mirror reflections in different branches."), ("35|3568", "142° parhelion", "22° in one branch, 120° in the next."),
        ("c|d (two outside reflections)", "120° parhelion", "Two side faces of neighbouring branches as an outside corner mirror. Faint: each reflection returns only a few per cent."), ("35|456, 345|46, 3527|… and others", "—", "White light spread along the parhelic circle, no spot."),
        ("35|35|46, 35|35|35, 35|46|57", "71.5°, 78.5°, 90° (three branches)", "Coloured in theory, but too faint to show in the simulation."), ("13|52, 13|42", "29° and 65° parhelia", "Through the top, out of a side, over the gap and out through the bottom of the next branch. Left out by Marko: they need thick crystals, which would not be branched and would not take plate orientation.")]

def head(ws, hs):
    for c, h in enumerate(hs, 1): x = ws.cell(1, c, h); x.font = B9; x.alignment = WRAP
def put(ws, r, vals):
    for j, v in enumerate(vals, 1): c = ws.cell(r, j, v); c.font = N9; c.alignment = WRAP
def widths(ws, w):
    for k, x in enumerate(w): ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = x

def main():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet("Branched plates"); ps = wb.create_sheet("Positions"); sc = wb.create_sheet("Schemes"); ow = wb.create_sheet("Option - wording"); sm = wb.create_sheet("No new names")
    head(ws, ["code"] + [s[0] for s in SCH] + ["Raypath", "Observation status", "Remarks", "Group", "Family", "Orientation class", "Rare", "Log code", "Flip of", "Proposed by"])
    r = 2
    for flip in (0, 1):
        for c, nm, L, cn, ray, fray, f, ob, lo, note in H:
            p = "flip " if flip else ""
            put(ws, r, [c + 10 * flip, p + nm, f"{p}branch parhelion {L}", p + cn, fray if flip else ray, None if flip else ob, "Mirrored in the horizon." if flip else note, "BRANCHED PLATES", p + "branched-plate parhelia", "Plate orientation", "yes", None if flip else lo, c if flip else None, ME if c == 930 and not flip else CL]); r += 1
    widths(ws, [7, 24, 26, 22, 20, 11, 70, 20, 26, 18, 6, 9, 8, 18]); ws.freeze_panes = "B2"
    suns = [0.01, 5, 10, 15, 20, 25, 30, 35, 40]
    head(ps, ["Least distance from the sun, inner edge"] + [f"sun {int(h)}°" for h in suns] + ["red (n 1.307), sun 0°", "blue (n 1.317), sun 0°"])
    for k, x in enumerate(H):
        v = [x[6](h, 1.31) for h in suns]
        put(ps, k + 2, [x[1]] + [round(dist(h, a), 1) if a is not None and a < 180 else "–" for h, a in zip(suns, v)] + [round(dist(0.01, x[6](0.01, n)), 1) for n in (1.307, 1.317)])
    for r_ in ps.iter_rows(min_row=2, min_col=2):
        for c in r_: c.number_format = "0.0"
    put(ps, 5, ["For comparison: 44° parhelion (two crystals)", 43.7]); ps.cell(5, 2).number_format = "0.0"
    c = ps.cell(7, 1, "Both lie on the parhelic circle. n = 1.31 for the main columns. Exact ray geometry for an untilted crystal."); c.font = N9
    widths(ps, [40] + [9] * 9 + [12, 12])
    head(sc, ["Column header (exactly as in the group tab)", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "Proposed by"])
    for k, s in enumerate(SCH): put(sc, k + 2, s)
    widths(sc, (36, 20, 64, 48, 56, 24))
    head(ow, ["Option (Distance scheme)", "Example", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    for k, s in enumerate(WORD): put(ow, k + 2, s)
    widths(ow, (22, 24, 34, 36, 40, 24))
    head(sm, ["Path through the branches", "Falls on", "Remarks"])
    for k, s in enumerate(SAME): put(sm, k + 2, s)
    widths(sm, (36, 36, 80))
    lines = ["How this workbook is laid out",
     "• Halos of one branched (stellar or sectored) plate in plate orientation: the light leaves one branch, crosses the gap and enters the next. In the raypath, | marks the gap.",
     "• They are single scattering of direct sunlight. What counts is the number of crystals, not how many times the light enters one. The two branches keep a fixed angle to each other, so these halos have positions of their own: 46° against the 44° of two separate plates. The same holds for a corner mirror formed by two outside faces of one crystal.",
     "• So they belong with the plate orientation, beside the pyramidal plates, as a crystal shape. The Log still has the 46° parhelion under multi-scattering, single crystal; it is to move here when the Log is rebuilt.",
     "• The simulation (tools/branched_plate_sim.c) uses six straight branches with ordinary prism faces at the tips and sides, in three shapes: slender, broad and sectored. Shapes in nature vary, so the brightness is a rough guide; the positions are exact. The 46° and 49° Parry arcs of two crystals have the same least distances, because a Parry crystal keeps its roll as a branch keeps its angle.",
     "• Codes 930–943 are placeholders.", STATUS]
    for r, t in enumerate(lines, 1): c = lg.cell(r, 1, t); c.font = B9 if r == 1 else N9; c.alignment = WRAP
    lg.column_dimensions["A"].width = 140
    wb.save(OUT); print("built")
if __name__ == "__main__": main()
