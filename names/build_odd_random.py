"""Odd radius circular halos (random orientation, pyramid crystals): 9°, 18°, 20°, 23°, 24° and 35° (work order step 3, 29 Dec 2026).
The term options are those of the 22° and 46° halos (build_parhelia.py). Wedges and radii are computed from the {10-11} pyramid with c/a = 1.6288."""
import sys, math, itertools
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from hierarchy_text import STATUS, HIER
from build_parhelia import ME, CL, B9, N9, WRAP, GREY, BLUE, OUT, RTERM, head, put, widths, first, opts_tab, check

CA = 1.6288
TILT = math.degrees(math.atan(CA * 2 / math.sqrt(3)))          # pyramid face normal from the main axis
def normal(f):
    if f in "12": return (0, 0, 1 if f == "1" else -1)
    a = math.radians((int(f[-1]) - 3) * 60); t = math.radians(90 if len(f) == 1 else TILT if f[0] == "1" else 180 - TILT)
    return (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))
def wedge(rp): p, q = (normal(x) for x in rp.split("-")); return 180 - math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(p, q))))))
def radius(w, n=1.31): return 2 * math.degrees(math.asin(n * math.sin(math.radians(w / 2)))) - w

# degree, code, raypaths (the reverse one second, where it is a different kind of raypath), faces in words, name by faces, log code
ROWS = [("9°", 1360, ["13-6", "3-16"], "a prism face and the pyramid face opposite to it", "opposite prism-pyramid", "9H"),
        ("18°", 1361, ["13-25"], "two pyramid faces, one from each end of the crystal", "cross-pyramid", "18H"),
        ("20°", 1362, ["13-16"], "two opposite pyramid faces of the same end", "opposite pyramid", "20H"),
        ("23°", 1363, ["1-23", "13-2"], "a basal face and a pyramid face of the other end", "basal-pyramid", "23H"),
        ("24°", 1364, ["13-5", "3-15"], "a prism face and a pyramid face, alternate faces round the crystal", "alternate prism-pyramid", "24H"),
        ("35°", 1365, ["13-15"], "two alternate pyramid faces of the same end", "alternate pyramid", "35H")]
for d, _, rps, *_x in ROWS:
    w = [wedge(r) for r in rps]; assert max(w) - min(w) < 1e-6 and abs(radius(w[0]) - int(d[:-1])) < 0.5, (d, w, radius(w[0]))
HDR = ["Odd radius circular - degrees", "Odd radius circular - faces", "Odd radius circular - orientation,raypath"]
SCH = [("Degrees", "The radius of the halo's inner edge: 9° halo, 18° halo, 20° halo, 23° halo, 24° halo, 35° halo. The odd radius plate arcs, column arcs and Parry arcs take their numbers from these.", "The names in use, and the number can be measured in the sky.", "Nothing tells that these halos belong together, or which ones share a crystal face.", ME),
       ("Faces", "The two crystal faces that the light goes through. Opposite and alternate tell how they stand round the crystal; cross-pyramid means one pyramid face from each end. The same rule would call the 22° halo the prism halo and the 46° halo the basal-prism halo.", "Says which faces a crystal must have, and one rule names all eight circular halos.", "Long, not in use, and says nothing of the size.", CL),
       ("Orientation-raypath", "ran 13-6, ran 13-25. Where light can go both ways through two different kinds of faces, the name gives the way that enters through the pyramid face, or for 23° through the basal face, as in Marko's list.", "Exact, and the same form as in the other tables.", "A code rather than a name.", ME)]
OPTS = [("Term", [("halo", "9° halo", "Follows the choice made for the 22° and 46° halos.", "Everybody knows it.", "Halo is also the word for every one of the phenomena.", ME), ("circular halo", "9° circular halo", "The same.", "Tells it from the 9° plate, column and Parry arcs.", "Long.", ME), ("ring", "9° ring", "The same.", "Short, and says what it looks like.", "An everyday word rather than a term.", CL)])]
def main():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"; pv = wb.create_sheet("Preview"); ws = wb.create_sheet("Odd radius circular halos"); sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); wd = wb.create_sheet("Wedges and radii")
    head(ws, ["code"] + HDR + ["Raypath", "What it is", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code"])
    for r, (d, code, rps, faces, nm, log) in enumerate(ROWS, 2):
        put(ws, r, [code, f"{d} halo", f"{nm} halo", "ran " + rps[0], ",".join(rps), f"Light goes through {faces}: a wedge of {wedge(rps[0]):.1f}°. Inner edge {radius(wedge(rps[0])):.1f}° from the light.", "x", "ODD RADIUS CIRCULAR HALOS", f"{d} halo", "Random orientation, pyramid crystals", "yes", "O", log])
        ws.cell(r, 5).number_format = "@"; ws.cell(r, 3).fill = BLUE
    widths(ws, (7, 14, 32, 14, 14, 74, 11, 28, 10, 22, 6, 6, 8)); ws.freeze_panes = "B2"
    cols = [(f"Degrees · {t}", 0, t) for t in RTERM] + [(f"Faces · {t}", 1, t) for t in RTERM]
    name = lambda x, s, t: f"{x[0] if s == 0 else x[4]} {t}"
    head(pv, ["code"] + [c[0] for c in cols] + ["Orientation-raypath"])
    for r, x in enumerate(ROWS, 2): put(pv, r, [x[1]] + [name(x, s, t) for _, s, t in cols] + ["ran " + x[2][0]], GREY)
    widths(pv, [7] + [22] * 3 + [38] * 3 + [18])
    for _, s, t in cols: check([name(x, s, t) for x in ROWS], (s, t))
    head(sc, ["Column header (exactly as in the group tab)", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "Proposed by"])
    for r, (h, s) in enumerate(zip(HDR, SCH), 2): put(sc, r, [h, *s], BLUE if s[-1] == CL else None)
    widths(sc, (36, 22, 80, 46, 50, 18)); opts_tab(op, OPTS)
    head(wd, ["Halo", "Wedge", "Radius, n = 1.31", "red, n = 1.3067", "blue, n = 1.3170", "Raypaths"])
    allr = sorted([(d, rps) for d, _, rps, *_x in ROWS] + [("22°", ["3-5"]), ("46°", ["1-3", "3-1"])], key=lambda z: radius(wedge(z[1][0])))
    for r, (d, rps) in enumerate(allr, 2):
        w = wedge(rps[0]); put(wd, r, [f"{d} halo", f"{w:.1f}°", f"{radius(w):.1f}°", f"{radius(w, 1.3067):.1f}°", f"{radius(w, 1.3170):.1f}°", ", ".join(x.replace("-", "") if d in ("22°", "46°") else x for x in rps)])
    put(wd, len(allr) + 3, [f"Pyramid faces {{10-11}}, c/a = {CA}: their normals are {TILT:.1f}° from the main axis. The radius is the angle of least deviation. The 22° and 46° halos are there for comparison."]); wd.cell(len(allr) + 3, 1).alignment = __import__("openpyxl").styles.Alignment(wrap_text=False)
    widths(wd, (12, 10, 16, 16, 16, 18))
    first(lg, ["How this workbook is laid out", "• Group: odd radius circular halos (Odd radius random in Marko's short names), codes 1360–1365 (placeholders). Each halo is a family of its own.",
        "• Raypath: the reverse way is listed where it enters through another kind of face (13-6 and 3-16). In random orientation both make the same halo; in plate, column and Parry orientation they make different arcs.",
        "• No persons' names, not even as search aliases (Marko): for most of these halos it is not certain who saw them first.",
        "• The halos of other pyramids and crystal forms (South Pole and Lascar halos) come with the exotics in step 7.", "• Observation status and log codes as in Marko's list.", "• Blue: Claude's additions, for Marko to judge.", *HIER, STATUS, "• The Raypath column is formatted as text."])
    wb.save(OUT + "halo_names_odd_radius_circular_halos.xlsx")
    for x in ROWS: print(x[1], f"{x[0]} halo", "|", f"{x[4]} halo", "|", ",".join(x[2]), f"| wedge {wedge(x[2][0]):.1f} radius {radius(wedge(x[2][0])):.2f}")
if __name__ == "__main__": main()
