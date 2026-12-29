"""Work order steps 2 and 3 (29 Dec 2026): plate parhelia (22°, 142°, 98°, 120° and their flips) and the halos of random orientation (22°, 46°, 120°, diffuse 120°).
Two workbooks. The 142° / 98° labels and their options are those of the tangent arcs (build_tangent.py) and the rotated Parry arcs. Positions and brightnesses: parhelia_facts.json, simulated with tools/prism_sim.c."""
import sys, json
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS, HIER

ME, CL = "Marko Riikonen", "Claude (for Marko to judge)"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY, BLUE = PatternFill("solid", fgColor="F2F2F2"), PatternFill("solid", fgColor="DDEBF7")
OUT = "/home/claude/names/"
F = json.load(open(OUT + "parhelia_facts.json"))

def head(ws, hs):
    for c, h in enumerate(hs, 1): x = ws.cell(1, c, h); x.font = B9; x.alignment = WRAP
def put(ws, r, vals, fill=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v); c.font = N9; c.alignment = WRAP
        if fill: c.fill = fill
def widths(ws, w):
    for k, x in enumerate(w): ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = x
def first(lg, lines):
    for r, t in enumerate(lines, 1): c = lg.cell(r, 1, t); c.font = B9 if r == 1 else N9; c.alignment = WRAP
    lg.column_dimensions["A"].width = 140
def opts_tab(op, opts):
    head(op, ["Choice", "Option", "Example", "Idea", "Strengths", "Weaknesses", "Proposed by"]); r = 2
    for ch, os_ in opts:
        for o in os_: put(op, r, [ch, *o], BLUE if o[-1] == CL else None); r += 1
    widths(op, (28, 24, 44, 60, 40, 46, 18))
def check(names, where):
    n = [x for x in names if x]; d = {x for x in n if n.count(x) > 1}; assert not d, (where, d)

# ================================================================ plate parhelia
TERM = ["parhelion", "plate arc", "plate"]
LAB = [("142° / 98°", None), ("A / B", ("A", "B")), ("B / A (swapped)", ("B", "A")), ("1 / 2", ("1", "2")), ("rb / br", ("rb", "br"))]
UNIT = {"rb": (0, "142°"), "br": (1, "98°")}
def pname(kind, flip, term=0, lab=0, short=0):
    """kind 22, rb, br, 120; flip None, upper, lower"""
    t = TERM[term]; f = f"{flip} flip " if flip else ""
    base = t if short and term == 0 else f"22° {t}"
    if kind == "22": return f + base
    if kind == "120": return f"{f}120° {t}"
    i, num = UNIT[kind]
    return f"{f}{num} {t}" if LAB[lab][1] is None else f"{flip + ' ' if flip else ''}rotated {'flip ' if flip else ''}{base} {LAB[lab][1][i]}"
def pfam(kind, flip, term=0, lab=0, short=0):
    pl = lambda x: x[:-3] + "ia" if x.endswith("parhelion") else x + "s"
    nm = pname(kind if kind != "br" else "rb", None, term, lab, short)
    if kind in ("rb", "br"):
        nm = f"142° and 98° {TERM[term]}" if LAB[lab][1] is None else nm.rsplit(" ", 1)[0]
        if flip: nm = "flip " + nm if LAB[lab][1] is None else nm.replace("rotated ", "rotated flip ")
        return pl(nm)
    return pl("flip " + nm) if flip else nm
U3 = {"rb": "3457,3567,3537,3575,3647", "br": "3653,3563,3573"}
ins = lambda s, b: ",".join(x[0] + b + x[1:] for x in s.split(","))
R120 = {None: "1342,1352,3568", "upper": "21342,21352,31568", "lower": "12341,12351,32568"}
PR = []
for kind, code, rp, raw, obs, log in (
    ("22", 1300, "35", "35", ("x", "x", "x"), ("PH", "UFPH", "LFPH")),
    ("rb", 1305, "3567", U3["rb"], ("?", "?", None), ("142PH", "UF142PH", None)),
    ("br", 1310, "3573", U3["br"], (None, None, None), (None, None, None)),
    ("120", 1315, "1342", None, ("x", "x", "x"), ("120PH", "UF120PH", "LF120PH"))):
    for i, fl in enumerate((None, "upper", "lower")):
        b = {None: "", "upper": "1", "lower": "2"}[fl]
        ray = R120[fl] if raw is None else (ins(raw, b) if fl else raw)
        cd = {"upper": "21342", "lower": "12341"}.get(fl, "1342") if kind == "120" else (rp[0] + b + rp[1:])
        PR.append(dict(kind=kind, flip=fl, code=code + i, ray=ray, cd="pla " + cd, obs=obs[i], log=log[i]))
WHAT = {"22": "Two prism faces 60° apart. 21.8° from the light at the horizon, farther to the side as the light rises; gone above 60.7°.",
        "rb": "The 22° parhelion turned by 120° in two further prism-face reflections, away from the light: 141.8° from it at the horizon. Regular hexagons make it with 3457 and 3567 alone.",
        "br": "The same turn the other way, so that the refraction comes back towards the light: 98.2° from it at the horizon, and nearer as the light rises. Regular hexagons make it with 3573 alone, and faintly; triangles and crystals with four prism faces make more.",
        "120": "No refraction of its own: two prism-face reflections turn the light by 120° in azimuth at every light elevation. White. Regular hexagons make it with 1342, triangles with 1352, rhombic crystals with 3568, which is then very bright."}
FLW = {"upper": " mirrored by the top basal face, with the light below the horizon: above the light source.", "lower": " mirrored by the bottom basal face: below the light source and the horizon."}
ALIAS = {("22", None): "sun dog; sundog; mock sun; paraselene (Moon); parhelion", ("22", "upper"): "subparhelion", ("22", "lower"): "subparhelion; subparhelia",
         ("120", None): "paranthelion; 120° sun dog", ("120", "upper"): "sub-120° parhelion", ("120", "lower"): "sub-120° parhelion"}
PH = ["Plate parhelia - degrees or labels", "Plate parhelia - orientation,raypath"]
PSCH = [("Parhelia", "The parhelia by their angle from the light source at the horizon: 22°, 142°, 98° and 120° parhelion. The 142° and 98° ones are the 22° parhelion rotated by 120°, and the reader can choose to call them so: rotated 22° parhelion A and B (Options). Flips are upper and lower flip parhelia: upper and lower tell their place relative to the light source.",
         "The names in use. One rule for four parhelia, and the 142° / 98° labels tie them to the tangent and Parry arcs of the same raypaths.", "The refraction parhelia keep to their number only at the horizon: with the light at 40° the 22°, 142° and 98° parhelia are 28°, 97° and 62° from it.", ME),
        ("Orientation-raypath", "pla 35, pla 3567, pla 3573, pla 1342, flips pla 315 and pla 325. Where a parhelion has several raypaths, the name gives the one that works in a regular hexagon.", "Exact, and the same form as in the other tables.", "A code rather than a name, with the other raypaths left out.", ME)]
POPT = [("Term", [("parhelion", "22° parhelion, upper flip 142° parhelion", "Follows the term chosen for the odd radius plate arcs.", "Established.", "", ME), ("plate arc", "22° plate arc, 120° plate arc", "The same.", "One word for all halos of plate crystals.", "They are spots, not arcs.", ME), ("plate", "22° plate, 120° plate", "The same, with arc dropped.", "Short.", "Reads as the crystal.", ME)]),
        ("The 22° parhelion's number", [("kept", "22° parhelion, lower flip 22° parhelion", "The full name.", "Clear beside the odd radius parhelia.", "Long.", ME), ("dropped", "parhelion, lower flip parhelion", "As observers speak. Only with the term parhelion.", "Short.", "Unclear beside the others.", CL)]),
        ("The rotated parhelia", [("142° / 98°", "142° parhelion, 98° parhelion", "The angle at the horizon.", "Describes them.", "Holds at the horizon only.", ME), ("A / B", "rotated 22° parhelion A, upper rotated flip 22° parhelion A", "A = 3457 unit, B = 3653 unit, as in the rotated tangent arcs.", "Says what they are.", "Letters to learn.", ME),
          ("B / A (swapped)", "rotated 22° parhelion B = 142°", "The one nearer the light source is A.", "", "", ME), ("1 / 2", "rotated 22° parhelion 1", "As in the rotated Parry arcs.", "", "", ME), ("rb / br", "rotated 22° parhelion rb", "As in the rotated Parry arcs.", "", "", ME)])]
def plate():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"; pv = wb.create_sheet("Preview"); ws = wb.create_sheet("Plate parhelia"); sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); po = wb.create_sheet("Positions")
    head(ws, ["code"] + PH + ["Raypath", "What it is", "Observation status", "Group", "Family", "Orientation class", "Rare", "Log code", "Search aliases"])
    for r, x in enumerate(PR, 2):
        put(ws, r, [x["code"], pname(x["kind"], x["flip"]), x["cd"], x["ray"], WHAT[x["kind"]] if not x["flip"] else "The " + pname(x["kind"], None) + FLW[x["flip"]], x["obs"], "PLATE PARHELIA", pfam(x["kind"], x["flip"]), "Plate orientation", None if x["code"] == 1300 else "yes", x["log"], ALIAS.get((x["kind"], x["flip"]))])
        ws.cell(r, 4).number_format = "@"
    widths(ws, (7, 28, 14, 34, 70, 11, 18, 28, 18, 6, 10, 40)); ws.freeze_panes = "B2"
    cols = [("Parhelia (default)", {})] + [(f"Parhelia · {LAB[i][0]}", dict(lab=i)) for i in range(1, 5)] + [("Parhelia · 22° dropped", dict(short=1)), ("Parhelia · 22° dropped · A / B", dict(short=1, lab=1))] + [(f"Parhelia · {t}", dict(term=i)) for i, t in ((1, "plate arc"), (2, "plate"))] + [("Parhelia · plate arc · A / B", dict(term=1, lab=1))]
    head(pv, ["code"] + [c[0] for c in cols] + [PSCH[1][0]])
    for r, x in enumerate(PR, 2): put(pv, r, [x["code"]] + [pname(x["kind"], x["flip"], **o) for _, o in cols] + [x["cd"]], GREY)
    fr = len(PR) + 3; pv.cell(fr, 1, "Family headings").font = B9; seen = []
    for x in PR:
        k = ("rb" if x["kind"] == "br" else x["kind"], bool(x["flip"]))
        if k not in seen: seen.append(k); put(pv, fr + len(seen), [None] + [pfam(k[0], k[1], **o) for _, o in cols])
    widths(pv, [15] + [34] * (len(cols) + 1)); pv.freeze_panes = "B2"
    for _, o in cols: check([pname(x["kind"], x["flip"], **o) for x in PR], o)
    head(sc, ["Column header (exactly as in the group tab)", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "Proposed by"])
    for r, (h, s) in enumerate(zip(PH, PSCH), 2): put(sc, r, [h, *s])
    widths(sc, (34, 22, 80, 46, 50, 18)); opts_tab(op, POPT)
    head(po, ["Light elevation", "22°: azimuth", "22°: distance", "142°: azimuth", "142°: distance", "98°: azimuth", "98°: distance", "120°: azimuth", "120°: distance"])
    for r, (h, d) in enumerate(F["pos"].items(), 2): put(po, r, [f"{h}°"] + [f"{v}°" for k in ("22", "142", "98", "120") for v in (360 - d[k][0] if d[k][0] > 180 else d[k][0], d[k][1])])
    r = len(F["pos"]) + 3; put(po, r, ["Azimuth and distance are from the light source, inner (red) edge of the refraction parhelia, exact ray geometry, n = 1.31. The parhelia stand at the elevation of the light, the flips as far on the other side of the horizon at the same azimuths."])
    put(po, r + 2, ["Light, in % of the 22° parhelion of regular hexagons", "light 5°", "light 20°", "light 40°"])
    for i, (k, lab) in enumerate((("142", "142°, regular hexagon"), ("98", "98°, regular hexagon"), ("98 trapezoid 3567", "98°, faces 3, 5, 6, 7 only"), ("120 hexagon", "120° by 1342, regular hexagon"), ("120 triangle", "120° by 1352, triangle"), ("120 rhombus", "120° by 3568, rhombus")), r + 3):
        put(po, i, [lab] + [f"{v:.0f}" if v >= 10 else f"{v:.2g}" for v in F["rel"][k]])
    put(po, r + 10, ["Simulated with tools/prism_sim.c, plates a fifth as high as they are wide, the same width between prism faces in every shape."])
    for q in (r, r + 10): po.cell(q, 1).alignment = Alignment(wrap_text=False)
    widths(po, [34] + [13] * 8)
    first(lg, ["How this workbook is laid out", "• Group: plate parhelia, codes 1300–1317 (placeholders). Each parhelion has an upper flip (light below the horizon) and a lower flip. Preview shows the names under every option; the main tab holds the default ones.",
        "• The 142° and 98° parhelia come from the same two raypath units as the rotated tangent, Wegener, Parry and Hastings arcs: 3457 (142°, A, rb) and 3653 (98°, B, br), and the label options are the same.",
        "• The 120° parhelion is placed here (Marko). The Liljequist parhelia, parhelic circles and fliphelia come in step 5, the 44° parhelion is in the indirect-light table and the 46° and 49° parhelia are in the branched plates.",
        "• Observation status as in Marko's list; the 98° parhelia and their flips have not been observed (Marko).", "• Blue: Claude's additions, for Marko to judge.", *HIER, STATUS, "• The Raypath column is formatted as text."])
    wb.save(OUT + "halo_names_plate_parhelia.xlsx"); print("plate parhelia", len(PR), [pname(x["kind"], x["flip"]) for x in PR])

# ================================================================ random orientation
RTERM = ["halo", "circular halo", "ring"]
RR = [("22° {T}", 1330, "35", "35", "Two prism faces 60° apart. Inner edge 21.8° from the light.", "x", "22H", None, "RANDOM HALOS", "ordinary halo; small halo", ()),
      ("46° {T}", 1331, "13", "13,31", "A basal and a prism face. Inner edge 45.7° from the light.", "x", "46H", "yes", "RANDOM HALOS", "large halo; great halo", ()),
      ("120° {T}", 1332, "3568", "3568", "Sharp, with its outer edge 120° from the light; the light ends there. Made by the raypaths that enter through a prism face, so it needs crystals whose cross-section is far from a regular hexagon. The reverse raypath is the same one seen from the other end.", None, None, "yes", "RANDOM HALOS", None, ()),
      ("front diffuse 120° halo", 1335, "1342", "1342,1352", "In and out through the basal faces, two prism-face reflections. A broad glow on the light's side of 120°, fading to nothing at 120°. No basal reflection, or an even number.", None, None, "yes", "DIFFUSE HALOS", None, ()),
      ("rear diffuse 120° halo", 1336, "12341", "12341,12351,3b568", "The same with one more reflection, from a basal face: a glow from 120° towards the antisolar point. The basal-face raypaths leave a dark gap at 120°. 3b568 does not: it glows from 120° on and ends in a blue edge about 30° from the antisolar point (150° from the light). With diamond-shaped crystals this is the part that may be observed (Marko).", None, None, "yes", "DIFFUSE HALOS", None, ())]
RSCH = [("Halos", "The halos by the angle of their edge from the light source: 22°, 46° and 120° halo. The diffuse 120° halos follow the diffuse halos: front on the light's side, rear on the antisolar side.", "The names in use, and one rule for all.", "The diffuse 120° halos have no edge of their own; 120° is the angle that divides them.", ME),
        ("Orientation-raypath", "ran 35, ran 13, ran 3568, ran 1342, ran 12341. Where a halo has several raypaths the name gives the first.", "Exact, and the same form as in the other tables.", "A code rather than a name.", ME)]
RH = ["Random halos - degrees", "Random halos - orientation,raypath"]
ROPT = [("Term", [("halo", "22° halo", "The name in use.", "Everybody knows it.", "Halo is also the word for every one of the phenomena.", ME), ("circular halo", "22° circular halo", "As in odd radius circular halos.", "Not mixed up with halo in the wide sense.", "Long.", CL), ("ring", "22° ring", "As the Finnish rengas.", "Short, and says what it looks like.", "An everyday word rather than a term.", CL)])]
FACT = [("Does 1342 / 1352 need a front and a rear diffuse halo?", "Yes, and 120° divides them exactly. Two prism-face reflections turn the light by 120° around the crystal's main axis, which can take it 0–120° from the light source. With a reflection from a basal face as well, the same turn takes it 120–180°. No raypath crosses over (simulated: no light on the wrong side)."),
        ("The dark gap at 120° (Marko's simulations)", "Confirmed for 1342, 1352 and their rear versions. Light can reach exactly 120° only in crystals whose main axis is at right angles to the light. The basal faces are then edge-on to the light, and nothing enters through them."),
        ("3b568, the 120° raypath with a basal reflection", "Kept in the rear diffuse 120° halo (Marko). It enters through a prism face, so it has no gap: it starts at 120° at about a tenth of the 22° halo's peak brightness and stays about level to 135°. In equally high crystals of the best shape for each it is about 25 times brighter than 12351 and several hundred times brighter than 12341. If it is there, it fills the rear side of the gap."),
        ("The blue edge of 3b568 (Marko)", "Confirmed: with rhombic crystals the light falls off steeply at 149–150° from the light source, 30–31° from the antisolar point, and blue reaches farther than red. At 150° blue is 2.4 to over 100 times brighter than red, depending on the crystal height; the place of the edge does not depend on it. Belongs to the blue edges, step 8 of the work order."),
        ("One diffuse halo, or adj and alt ones?", "One on each side. 1342 (adjacent faces) and 1352 (alternate faces) do look different in one and the same crystal height, but the height moves the glow far more than the raypath does: 1342 peaks at 119° in thin plates, at 97° when the crystal is as high as it is wide and at 42° in columns three times higher."),
        ("Brightness", "Peak brightness against the 22° halo from regular hexagons, all crystals as high as they are wide, each raypath in its best shape: 3568 0.7, 3b568 0.1, 1352 0.009, 12351 0.004, 1342 0.0025, 12341 0.00015."),
        ("Other halos of random orientation", "The 87° and 116° clouds, the diffuse-c flipanthelic halo and the random flipanthelion of Marko's list are in the Diffuse halos table (front B and D, rear A, rear flipanthelion). The odd radius circular halos (9°–35°) have their own table. The raypaths of the 142° and 98° parhelia make only faint diffuse light in random orientation and are not listed.")]
def rnd():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"; ws = wb.create_sheet("Random halos"); sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); pv = wb.create_sheet("Preview"); ck = wb.create_sheet("Checked")
    head(ws, ["code"] + RH + ["Raypath", "What it is", "Observation status", "Group", "Family", "Orientation class", "Rare", "Log code", "Search aliases"])
    for r, (nm, code, cd, ray, wh, obs, log, rare, grp, al, blue) in enumerate(RR, 2):
        n = nm.replace("{T}", RTERM[0]); put(ws, r, [code, n, "ran " + cd, ray, wh, obs, grp, n, "Random orientation", rare, log, al]); ws.cell(r, 4).number_format = "@"
        for b in blue: ws.cell(r, b).fill = BLUE
    widths(ws, (7, 26, 14, 20, 80, 11, 18, 26, 18, 6, 9, 30)); ws.freeze_panes = "B2"
    head(sc, ["Column header (exactly as in the group tab)", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "Proposed by"])
    for r, (h, s) in enumerate(zip(RH, RSCH), 2): put(sc, r, [h, *s])
    widths(sc, (34, 22, 80, 46, 50, 18)); opts_tab(op, ROPT)
    head(pv, ["code"] + [f"Halos · {t}" for t in RTERM] + ["Orientation-raypath"])
    for r, x in enumerate(RR, 2): put(pv, r, [x[1]] + [x[0].replace("{T}", t) for t in RTERM] + ["ran " + x[2]], GREY)
    widths(pv, [7] + [28] * 4)
    head(ck, ["Question", "Answer from ray geometry and simulation (tools/prism_sim.c)"])
    for r, x in enumerate(FACT, 2): put(ck, r, x)
    widths(ck, (46, 120))
    first(lg, ["How this workbook is laid out", "• Halos of randomly oriented crystals, codes 1330–1336 (placeholders). The 22°, 46° and 120° halos are families of one halo each. The diffuse 120° halos have DIFFUSE HALOS as their group and join that table at consolidation.",
        "• The other diffuse halos of random orientation are in halo_names_diffuse_halos.xlsx, the odd radius circular halos in halo_names_odd_radius_circular_halos.xlsx.", "• The 120° halo is 3568 alone (Marko): only light that enters through a prism face reaches 120° itself.",
        "• Blue: Claude's additions, for Marko to judge (in Options).", *HIER, STATUS, "• The Raypath column is formatted as text. b = either basal face."])
    wb.save(OUT + "halo_names_random_halos.xlsx"); print("random halos", len(RR))
if __name__ == "__main__": plate(); rnd()
