"""Indirect-light halos that are not pole circles: two-crystal (multiple-scattering) halos, and halos lit by a reflection from a surface (water, smooth ice).
From Marko's table of 23 Dec 2026, with the six Parry arcs separate; positions from parry_geometry.py, brightness from tools/two_crystal_sim.c (ms_scores.json).
{Y} = flipsun or fliphelion."""
import sys, json
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS
import parry_geometry as g

ME, CL = "Marko Riikonen", "Claude, accepted by Marko"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/halo_names_indirect_light.xlsx"
SC = json.load(open("/home/claude/names/ms_scores.json"))
SUNS = ["3", "10", "20", "30", "45", "60"]
def val(x): return max(x[0], 0) if x else 0
BASE = {s: max(val(v) for v in SC["44° tangent arc"][s]) for s in SUNS}
def rel(keys, side):
    """how much the best of the listed simulation entries stands out, 44° tangent arc = 1; side 0 above the horizon, 1 below"""
    return {s: max([val(SC[k][s][side]) / BASE[s] for k in keys] or [0]) for s in SUNS}

# code, path name, what it is, short name, place name (or None), code name, status, log code, where, simulation entries, family, not in Marko's table?
# One row for both orders of the two crystals: they cannot be told apart in practice (Marko, 23 Dec 2026).
R = [
 (890, "parhelion–parhelion", "The parhelion of the parhelion.", "44° parhelion", None, "pla 35–pla 35", "x", "44PH", "On the parhelic circle, 44° from the sun at the closest.", ["44° parhelion", "44° parhelion, flip twice"], "44° parhelia", 0),
 (891, "parhelion–flip parhelion", "The 44° parhelion mirrored in the horizon.", "flip 44° parhelion", None, "pla 35–pla 325", None, None, "On the flip parhelic circle.", ["flip 44° parhelion"], "flip 44° parhelia", 1),
 (892, "tangent arc–tangent arc", "The tangent arc of the tangent arc.", "44° tangent arc", None, "col 35–col 35", "x", "44TA", "44° above and below the sun.", ["44° tangent arc"], "44° tangent arc", 0),
 (893, "parhelion–tangent arc", "Mainly the tangent arc of the parhelion, with the parhelion of the tangent arc beside it.", "parhelion–tangent arc", "Borlänge arc", "pla 35–col 35", "x", "BA", "22° above and below the parhelion, about 30° from the sun at every sun elevation.", ["parhelion–tangent arc"], "parhelion–tangent arcs", 0),
 (897, "zenith arc–tangent arc", "Mainly the tangent arc of the zenith arc.", "zenith arc–tangent arc", None, "pla 13–col 35", None, None, "22° above the zenith arc: close to the zenith at sun 10–20°.", ["zenith arc–tangent arc"], "zenith arc–tangent arc", 0),
 (899, "horizon arc–tangent arc", "The tangent arc of the lower horizon arc, or the lower horizon arc of the tangent arc.", "horizon arc–tangent arc", None, "pla 32–col 35", None, None, "22° above the lower horizon arc with the sun above 58°. At the place of the lower horizon arc with the sun at 36–58°, when the sun itself cannot make that arc.", ["horizon arc–tangent arc"], "horizon arc–tangent arc", 0),
 (901, "parhelion–120° parhelion, 98°", "The 120° parhelion of the parhelion, on the sun's side.", "MS 98° parhelion", None, "pla 35–pla 1342, 98°", None, None, "On the parhelic circle at the place of the single-crystal 98° parhelion.", ["MS 98° parhelion"], "MS 98° and 142° parhelia", 0),
 (902, "parhelion–120° parhelion, 142°", "The 120° parhelion of the parhelion, on the far side.", "MS 142° parhelion", None, "pla 35–pla 1342, 142°", None, None, "On the parhelic circle at the place of the single-crystal 142° parhelion.", ["MS 142° parhelion"], "MS 98° and 142° parhelia", 0),
 (910, "{Y}–tangent arc", "The tangent arc of the {Y}, or the tangent arc mirrored in the horizon.", "MS flip tangent arc", None, "pla 1–col 35", None, None, "22° above and below the {Y}. Same place as the reflection tangent arc (921).", ["flipsun–tangent arc"], "MS flip tangent arc", 0),
 (912, "{Y}–parhelic circle", "The parhelic circle of the {Y}.", "MS flip parhelic circle", None, "pla 1–pla 3", None, None, "Below the horizon, at the place of the single-crystal flip parhelic circle.", ["flipsun–parhelic circle"], "MS flip parhelic circle", 0),
 (913, "flip parhelion–tangent arc", "893 mirrored in the horizon.", "flip parhelion–tangent arc", "flip Borlänge arc", "pla 325–col 35", None, None, "22° above and below the flip parhelion.", ["flip parhelion–tangent arc"], "flip parhelion–tangent arcs", 0),
 (917, "{Y}–22° halo", "The 22° halo of the {Y}.", "MS flip 22° halo", None, "pla 1–ran 35", None, None, "A 22° halo around the {Y}. Same place as the reflection 22° halo (924).", ["flipsun–22° halo"], "MS flip 22° halo", 1),
 (920, "surface–{Y}", "The {Y} of the sun's reflection.", "reflection {Y}", None, "surface–pla 2", "x", "RFH", "On the light source itself: seen against an opaque cloud in front of the sun.", None, "reflection {Y}", 0),
 (921, "surface–tangent arc", "The tangent arc of the sun's reflection.", "reflection tangent arc", None, "surface–col 35", "x", "RTA", "22° above and below the sun's mirror image.", ["reflection tangent arc"], "reflection tangent arc", 0),
 (923, "surface–parhelion", "The parhelion of the sun's reflection.", "reflection parhelion", None, "surface–pla 35", None, None, "Below the horizon, beside the sun's mirror image: only for an observer above the crystals. Its flip lies on the ordinary parhelion.", None, "reflection parhelia", 0),
 (924, "surface–22° halo", "The 22° halo of the sun's reflection.", "reflection 22° halo", None, "surface–ran 35", None, None, "A 22° halo around the sun's mirror image: a second arc inside the 22° halo with the sun below 22°.", ["reflection 22° halo"], "reflection 22° halo", 0),
]
P6, RP = list(g.ARCS), {k: v[0] for k, v in g.ARCS.items()}
NP = lambda n: n + " Parry"
up = lambda n: n.startswith("upper")
def deg(x): return f"{round(x):+d}°".replace("-", "−").replace("+0°", "0°")
def rng(a, b): return f"light elevation {deg(a)} to {deg(b)}"
def fn(n): return lambda h: g.arc(n, h)
SAME = lambda h: h
def dual(f1, g1, f2, g2):
    """both orders together: light range, least distance and the light elevations where it is reached"""
    q = [x for x in (g.pair(f1, g1), g.pair(f2, g2)) if x]; m = min(x[2] for x in q)
    return min(x[0] for x in q), max(x[1] for x in q), m, sorted({round(x[3]) for x in q if x[2] < m + 0.15})
RANGE = {n: g.pair(SAME, fn(n))[:2] for n in P6}
PH = {n: (max(a, -60.7), min(b, 60.7)) for n, (a, b) in RANGE.items()}      # parhelia end at light elevation 60.7°
PP = [(n, n) for n in P6] + [("upper vex", "upper shallowcave"), ("lower vex", "lower shallowcave"), ("upper deepcave", "upper vex"), ("lower deepcave", "lower vex")]
for k, n in enumerate(P6):          # tangent arc and Parry
    lo, hi, m, at = dual(g.tangent(up(n)), fn(n), fn(n), g.tangent(up(n)))
    R.append((950 + k, f"tangent arc–{NP(n)}", f"The {n} Parry arc of the tangent arc, or the tangent arc of the {n} Parry arc.", f"tangent arc–{NP(n)}", None, f"col 35–Par {RP[n]}", None, None,
              f"{m:.0f}° from the light at the closest, at light elevation {' and '.join(deg(a) for a in at)}; {rng(lo, hi)}.", [f"tangent arc–{n}"], "tangent arc–Parry arcs", 0))
for k, (a, b) in enumerate(PP):     # Parry and Parry
    lo, hi, m, at = g.pair(fn(a), fn(b)); d = 46 if a == b else 49
    assert round(m) == d, (a, b, m)
    R.append((960 + k, f"{NP(a)}–{NP(b)}", f"The {b} Parry arc of the {a} Parry arc.", f"{d}° {NP(a)}" if a == b else f"{d}° {a}–{b.split()[1]} Parry", None, f"Par {RP[a]}–Par {RP[b]}", None, None,
              f"{m:.1f}° from the light at the closest, at light elevation {deg(at)}; {rng(lo, hi)}.", [f"{a}–{b}"], f"{d}° Parry arcs", 0))
for k, n in enumerate(P6):          # parhelion and Parry
    v = n == "upper vex"
    R.append((970 + k, f"parhelion–{NP(n)}", f"Mainly the {n} Parry arc of the parhelion.", f"parhelion–{NP(n)}", "Naapurinvaara arc" if v else None, f"pla 35–Par {RP[n]}", "x" if v else None, "NVA" if v else None,
              f"{'Above' if up(n) else 'Below'} the parhelion, at the height of the {n} Parry arc; {rng(*PH[n])}.", [f"parhelion–{n}"], "parhelion–Parry arcs", 0))
for k, n in enumerate(P6):          # Parry and flipsun
    R.append((980 + k, f"{NP(n)}–{{Y}}", f"The {n} Parry arc mirrored in the horizon.", f"MS flip {NP(n)}", None, f"Par {RP[n]}–pla 1", None, None,
              f"At the place of the single-crystal flip {n} Parry arc; {rng(*RANGE[n])}.", [f"{n}–flipsun"], "MS flip Parry arcs", 0))
for k, n in enumerate(P6):          # Parry and flip parhelion
    R.append((990 + k, f"{NP(n)}–flip parhelion", f"{970 + k} mirrored in the horizon.", f"flip parhelion–{NP(n)}", "flip Naapurinvaara arc" if n == "upper vex" else None, f"Par {RP[n]}–pla 325", None, None,
              f"{'Below' if up(n) else 'Above'} the flip parhelion; {rng(*PH[n])}.", [f"{n}–flip parhelion"], "flip parhelion–Parry arcs", 1))
for k, n in enumerate(P6):          # surface reflection and Parry: the sun's mirror image is always below the horizon
    lo, hi = RANGE[n]; a, b = max(0, -hi), min(90, -lo)
    if b <= a + 0.1: continue
    R.append((1000 + k, f"surface–{NP(n)}", f"The {n} Parry arc of the sun's reflection.", f"reflection {NP(n)}", None, f"surface–Par {RP[n]}", None, None,
              f"{'Above' if up(n) else 'Below'} the sun's mirror image; sun {a:.0f}° to {b:.0f}°.", [f"reflection {n}"], "reflection Parry arcs", 0))
for k, n in enumerate(["upper shallowcave", "lower deepcave", "upper vex", "lower vex"]):    # zenith arc and Parry
    first, second = g.pair(g.zenith, fn(n)), g.pair(fn(n), g.zenith); q = [x for x in (first, second) if x]
    what = [t for x, t in ((first, f"the {n} Parry arc of the zenith arc"), (second, f"the zenith arc of the {n} Parry arc")) if x]
    t = " or ".join(what)
    R.append((1010 + k, f"zenith arc–{NP(n)}", t[0].upper() + t[1:] + ".", f"zenith arc–{NP(n)}", None, f"pla 13–Par {RP[n]}", None, None,
              rng(min(x[0] for x in q), max(x[1] for x in q)).capitalize() + ".", [f"zenith arc–{n}"], "zenith arc–Parry arcs", 1))
R += [
 (1020, "parhelion–opposite parhelion", "The left parhelion of the right parhelion and the other way round.", "0° parhelion", None, "pla 35–pla 53", None, None, "On the light source, drawn out along the parhelic circle.", None, "0° halos", 0),
 (1021, "tangent arc–opposite tangent arc", "The lower tangent arc of the upper one and the other way round.", "0° tangent arc", None, "col 35–col 53", None, None, "Around the light source.", None, "0° halos", 0),
 (1022, "tangent arc–opposite Parry", "A lower Parry arc of the upper tangent arc and so on.", "0° tangent arc–Parry", None, "col 35–Par 57, 0°", None, None, "Around the light source.", None, "0° halos", 0),
 (1023, "Parry–opposite Parry", "A lower Parry arc of an upper one and so on. The reversed raypaths (48 and 57, 35 and 46, 53 and 64) bring the light exactly back.", "0° Parry", None, "Par 48–Par 57", None, None, "On the light source for the reversed raypaths, otherwise up to 21° above or below it.", None, "0° halos", 0),
]
SCH = [
 ("Indirect - path", "Path", "The two halos the light goes through, in full words. It reads both ways, parhelion <–> tangent arc, so it does not claim which crystal came first. With a Parry arc and a mirror (flipsun, flip parhelion) the Parry arc is written first, as the arc that is mirrored: upper vex Parry–flipsun.",
  "One rule for every halo, however many are found. It covers reflected light and horizon glow too.", "Reads as a recipe rather than a name. \"surface\" has to be learned as a reflecting surface: a surface halo is something else.", ME),
 ("Indirect - short names", "Short names", "A short name where there is one: the least distance from the sun (44° parhelion, 46° upper vex Parry, 0° tangent arc), MS + the single-crystal name for halos at the place of a known or mirrored halo (MS 142° parhelion, MS flip tangent arc), reflection + the name for light reflected from a surface. The path for the rest. Marko's name column without the shortened words (tanarc, zenarc, horarc, parhcircle).",
  "The names in use today, and the number tells 44° (plates, columns), 46° and 49° (Parry crystals) apart.", "Three ideas in one scheme, and many halos have only the path.", ME),
 ("Indirect - short names, places", "Short names with places", "As Short names, but with the display places for the two that have one: Borlänge arc and Naapurinvaara arc (the upper vex one).",
  "Real names, already in the Display Log.", "A place says nothing about the halo.", ME),
 ("Indirect - orientation,raypath", "Orientation-raypath", "The codes of the two crystals: pla 35–col 35. Only the main raypaths are given.",
  "Exact, and fits the other tables. Tells plate from Parry where a halo has both.", "A code, long, and many of these halos have several raypaths.", ME),
]
MT = [
 ("parhelion -> parhelion", "44° parhelion", "890"), ("tanarc -> tanarc", "44° tanarc", "892"),
 ("parhelion <-> tanarc", "tanarc-parhelion", "893"), ("parhelion <-> (uppervex) Parry", "(uppervex) Parry-parhelion", "974; with the other five Parry arcs 970–975"),
 ("phc+120ph+ph <-> tanarc", "22° parhelic circle, parhcircle-tanarc", "In the MS pole circles workbook"), ("phc+120ph+ph <-> cz", "46° MS zenith arc extension, parhcircle-zenarc", "In the MS pole circles workbook"),
 ("flipsun <-> tanarc", "flipsun-tanarc", "910"), ("flip parhelion <-> tanarc", "flip-parhelion-tanarc", "913"),
 ("zenith arc <-> tanarc", "zentanarc, zenarc-tanarc", "897"), ("horizon arc <-> tanarc", "hortanarc, horarc-tanarc", "899: very faint in the simulation"),
 ("parhelion <-> 120° parhelion", "98° MS parhelion, 142° MS parhelion", "901 and 902"), ("flipsun <-> parhelic circle", "MS flip-parhelic circle", "912"),
 ("flipsun -> flipsun", "MS flipsun, flipsun-flipsun", "Left out: it lies on the light source"),
 ("flipsun <-> Parry", "MS-Parry, flipsun-Parry", "980–985, named MS flip … Parry to match MS flip parhelic circle"), ("Parry -> Parry", "44° Parry", "960–969: 46° Parry (the same arc twice) and 49° Parry (two neighbouring arcs)"),
 ("water -> flipsun", "reflection flipsun", "920"), ("water -> tanarc", "reflection tanarc", "921"), ("water -> Parry", "reflection Parry", "1001–1005. The upper shallowcave and lower deepcave arcs need light from above and cannot come from a surface below"), ("water -> parhelion", "reflection parhelion", "923"),
 ("not in the table", "46° parhelion (Log 46PH)", "In the branched plates workbook: one crystal, lit by the sun directly"),
]
LEFT = [
 ("horizon arc–Parry", "The Parry arcs of the lower horizon arc, or the lower horizon arc of the Parry arcs.", "At most a third of the 44° tangent arc, at sun 60°."),
 ("120° parhelion–tangent arc, 120° parhelion–Parry", "Brighter places on the Bravais circle and on the Parry circles.", "Part of the circles in the MS pole circles workbook."),
 ("flipsun–flipsun", "Lies on the light source.", "Left out by Marko."),
 ("integrated tangent arc", "Horizon glow through column crystals.", "The tangent arc follows the light elevation one to one, while the zenith arc stands almost still (Marko). For a glow from 10° below to 10° above the horizon the zenith arc light stays within 58–60°, the tangent arc light spreads over 17–35°."),
 ("letter and other schemes for the Parry arcs", "Only the descriptive names (vex, shallowcave, deepcave) are used here.", "Six arcs times all the schemes of the Parry tables would be too much (Marko)."),
]
Y = ["flipsun", "fliphelion"]
def cls(code): return "Reflected light" if 920 <= code < 930 or 1000 <= code < 1010 else "Multiple scattering"
def head(ws, hs):
    for c, h in enumerate(hs, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
def put(ws, r, vals, fill=None):
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v); c.font = N9; c.alignment = WRAP
        if fill: c.fill = fill
def notes(ws, r, texts):
    for t in texts: r += 1; ws.cell(r, 1, t).font = N9
def widths(ws, w):
    for k, x in enumerate(w): ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = x

def main():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet("Indirect-light halos"); pv = wb.create_sheet("Preview"); sc = wb.create_sheet("Schemes"); oy = wb.create_sheet("Option - flipsun")
    px = wb.create_sheet("Parry positions"); st = wb.create_sheet("How bright"); cd = wb.create_sheet("Left out"); mt = wb.create_sheet("From Marko's table")
    head(ws, ["code"] + [s[0] for s in SCH] + ["What it is", "Observation status", "Where it is", "Group", "Family", "Light source class", "Rare", "Mark", "Log code", "Proposed by"])
    for k, x in enumerate(R):
        code, pa, hh, sh, pl, cn, ob, lo, wh, sim, fam, new = x
        put(ws, k + 2, [code, pa, sh, pl or sh, cn, hh, ob, wh, "INDIRECT-LIGHT HALOS", fam, cls(code), "yes", "R" if cls(code)[0] == "R" else "M", lo, CL if new else ME])
    widths(ws, [7, 44, 36, 36, 24, 50, 11, 62, 24, 28, 20, 6, 6, 9, 18]); ws.freeze_panes = "B2"
    cols = [(i, y) for i in range(4) for y in (Y if i < 3 else [""])]
    head(pv, ["code"] + [f"{SCH[i][1]} · {y}" if y else SCH[i][1] for i, y in cols])
    for k, x in enumerate(R): put(pv, k + 2, [x[0]] + [ws.cell(k + 2, 2 + i).value.replace("{Y}", y) for i, y in cols], GREY)
    widths(pv, [7] + [44] * len(cols)); pv.freeze_panes = "B2"
    head(sc, ["Column header (exactly as in the group tab)", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "Proposed by"])
    for k, s in enumerate(SCH): put(sc, k + 2, s)
    widths(sc, (30, 22, 74, 50, 50, 24))
    head(oy, ["Option", "Example", "Idea", "Proposed by"])
    put(oy, 2, ["flipsun", "reflection flipsun; flipsun–tangent arc", "Flip + sun.", ME]); put(oy, 3, ["fliphelion", "reflection fliphelion; fliphelion–tangent arc", "Matches helic and fliphelic arc, parhelion and anthelion, and does not name the sun when the light is a lamp or the Moon.", ME])
    put(oy, 4, ["To be used everywhere on the site, not only in this table. The plate and Parry flipsuns themselves have no table yet: they are in step 5 of the work order."])
    widths(oy, (22, 50, 70, 18))
    q = lambda v: "–" if v is None else round(v, 1)
    head(px, ["Arc or pair", "Least distance", "At light elevation", "Light elevations", "Elevation at sun 3°"] + [f"sun {s}°" for s in SUNS[1:]])
    rows = [(f"{n} Parry alone", SAME, fn(n)) for n in P6] + [(f"{a} → {b}", fn(a), fn(b)) for a, b in PP]
    for n in P6: rows += [(f"tangent arc → {n}", g.tangent(up(n)), fn(n)), (f"{n} → tangent arc", fn(n), g.tangent(up(n)))]
    r = 2
    for nm, f1, f2 in rows:
        x = g.pair(f1, f2)
        if not x: continue
        e = [(lambda e1: None if e1 is None else f2(e1))(f1(int(s))) for s in SUNS]
        put(px, r, [nm, round(x[2], 1), round(x[3], 1), f"{x[0]:.0f} to {x[1]:.0f}"] + [q(v) for v in e]); r += 1
    notes(px, r, ["Exact ray geometry in the solar vertical, straight above and below the light source; n = 1.31, untilted crystals. Upper with upper and lower with lower only: the pairs that bend the light the same way.",
                  "The same Parry arc twice comes to 46.0° and two neighbouring arcs to 49.4°. These are also the distances of the 46° and 49° parhelia of branched plates: a Parry crystal keeps its roll as a branch keeps its angle, so the two passes cannot both be at minimum deviation, as they are at 43.7° in the 44° tangent arc."])
    widths(px, (44, 9, 10, 14, 11, 9, 9, 9, 9, 9)); px.freeze_panes = "B2"
    head(st, ["code", "Path"] + [f"above the horizon, sun {s}°" for s in SUNS] + ["best above", "at sun", "best below", "at sun"])
    rows = []
    for x in [x for x in R if x[9]]:
        a, b = rel(x[9], 0), rel(x[9], 1); ka, kb = max(a, key=a.get), max(b, key=b.get); rows.append((max(a[ka], b[kb]), x, a, ka, b, kb))
    f = lambda v: round(v, 1) if v >= 0.05 else "–"
    r = 2
    for _, x, a, ka, b, kb in sorted(rows, key=lambda z: -z[0]):
        put(st, r, [x[0], x[1].replace("{Y}", "flipsun")] + [f(a[s]) for s in SUNS] + [f(a[ka]), ka + "°" if a[ka] >= 0.05 else "–", f(b[kb]), kb + "°" if b[kb] >= 0.05 else "–"])
        for c in range(3, 13): st.cell(r, c).number_format = "0.0"
        r += 1
    notes(st, r, ["How much each halo stands out from the sky around it, compared with the 44° tangent arc (= 1, its brighter side) at the same sun elevation. Below the horizon counts for lamps and for observers above the crystals.",
                  "Two-crystal simulation by Claude (tools/two_crystal_sim.c, n = 1.31): plate, column, Parry and random crystals in equal amounts, optical depth 0.5 each; tilts 0.7° (plates, columns) and 0.4° (Parry); height to diameter 0.1, 2.5, 1.5 and 1.0. Reflection halos: calm water; smooth ice reflects nearly as much.",
                  "Real displays seldom have as many Parry crystals as plates or columns, so the Parry rows are upper limits. Use the numbers for ranking, not as brightnesses. Halos that need the sun below the horizon show a dash."])
    widths(st, (7, 48, 10, 10, 10, 10, 10, 10, 8, 8, 8, 8)); st.freeze_panes = "C2"
    head(cd, ["Halo", "What it is", "Why left out"])
    for k, x in enumerate(LEFT): put(cd, k + 2, x)
    widths(cd, (44, 60, 90))
    head(mt, ["Path in Marko's table", "Name there", "Where it is now"])
    for k, x in enumerate(MT): put(mt, k + 2, x)
    widths(mt, (34, 46, 90))
    lines = ["How this workbook is laid out",
     "• Indirect-light halos: the light source is not the sun, Moon or lamp itself but something it lights. Three classes: multiple scattering (the light of another crystal's halo), horizon glow, and reflected light (from a surface: water or smooth ice). The circles around the zenith and nadir, the horizon glow included, are in halo_names_ms_pole_circles.xlsx.",
     "• Halos made by one crystal that the light meets twice, such as the 46° parhelion of a branched plate, are not here: one crystal lit by the sun is single scattering. They are in halo_names_branched_plates.xlsx.",
     "• \"surface\" in a path name means that a surface reflects the light up to the crystals: surface–tangent arc. It was \"water\" first, but the reflection flipsun has very likely come from bright ice too (Marko). Halos made by crystals lying on a surface (surface halos) are another matter and not here.",
     "• Preview shows the finished names. In the main tab {Y} = flipsun or fliphelion (Option - flipsun).",
     "• One row for both orders of the two crystals. For parhelion–tangent arc and parhelion–Parry the parhelion comes first in the main one: in simulations with thin plates (height to diameter 0.05 and 0.1) it is mostly 3–5 times the brighter.",
     "• The Parry arcs have the descriptive names only: vex, shallowcave and deepcave, upper and lower. Rows whose light range is below the horizon (upper deepcave, lower shallowcave) are the mirror-image partners for light from below. A mirrored arc goes by the name of the arc that is mirrored: upper vex Parry–flipsun lies below the flipsun, where the flipsun's own lower vex Parry arc is.",
     "• 46° and 49° Parry: see the tab Parry positions. The 0° halos (the two crystals bend the light in opposite directions) are listed for completeness: they lie on the light source.",
     "• The Proposed by column tells which rows were not in Marko's table. He accepted them on 23 Dec 2026.",
     "• How bright and Left out hold the simulation results. Codes 890–1023 are placeholders.", STATUS]
    for r, t in enumerate(lines, 1):
        c = lg.cell(r, 1, t); c.font = B9 if r == 1 else N9; c.alignment = WRAP
    lg.column_dimensions["A"].width = 140
    wb.save(OUT); print("built", len(R), "rows")
if __name__ == "__main__": main()
