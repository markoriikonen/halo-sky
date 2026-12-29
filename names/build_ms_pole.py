"""Multiple-scattering pole circles: circles around the zenith and nadir made when the light of the parhelic circle passes through a second crystal,
and the integrated zenith arc lit by a glow at the horizon. Third table of the Pole arcs naming group: it takes its wordings from build_pole.py.
Names are stored once per scheme as templates with slots."""
import sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS
from build_pole import WORDING
import parry_geometry as g

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/halo_names_ms_pole_circles.xlsx"

KINDS = ["zenith", "nadir", "upper horizon", "lower horizon"]
LET, NUM = ["A", "B", "C", "D"], ["A1", "A2", "B1", "B2"]
RAY = {"P": ["31", "61", "13", "16"], "L": ["13", "23", "31", "32"]}
FRAY = {"P": ["361", "631", "136", "163"], "L": ["123", "213", "312", "321"]}
CODE = {"P": "Par", "L": "pla"}
LIGHT = ["0…+32", "-32…0", "-58…-90", "+58…+90"]
WHERE = ["+58…+90, at the elevation of the zenith arc", "-58…-90, at the elevation of the nadir arc", "0…-32, at the elevation of the upper horizon arc", "0…+32, at the elevation of the lower horizon arc"]
FWHERE = ["-58…-90", "+58…+90", "0…+32", "0…-32"]
FPAIR = [1, 0, 3, 2]      # the flip circle also comes from the flip parhelic circle through the MIR partner's raypath

# (orientation of the crystal that makes the pole arc: P Parry / L plate / C column, kind, index)
HALOS = [("P", "46", i) for i in range(4)] + [("L", "46", i) for i in range(4)] + [("C", "22", i) for i in range(2)] + [("P", "int", i) for i in range(2)] + [("L", "int", i) for i in range(2)] + [("Y", "par", i) for i in range(6)]
P6 = list(g.ARCS)
OBS = {("L", "46", 0): "x", ("C", "22", 0): "x", ("L", "int", 0): "x"}
LOG = {("C", "22", 0): "BC", ("L", "int", 0): "IZA"}

SCHEMES = ["Descriptive", "Alphabets", "Alphas & nums", "Orientation-raypath"]
HDR = {"Descriptive": "MS pole circles - zenith-nadir-horizon (descriptive)", "Alphabets": "MS pole circles - ABCD (successive letter MIR pairs)",
       "Alphas & nums": "MS pole circles - AB,12 (alphas & num)", "Orientation-raypath": "MS pole circles - source halo,orientation,raypath"}

def template(s, h):
    """slots: {O}/{S} orientation word before/after as in the pole arcs, {E} zenith/nadir phrase with MS, {H} horizon phrase, {R} the 22° circle, {B} circle or Bravais circle after a Parry arc, {I} integrated or fixed, {C} arc or circle after it, {K}/{X} letter schemes' word and suffix"""
    o, kind, i = h
    if kind == "par": return f"PC–Par {g.ARCS[P6[i]][0]}" if s == "Orientation-raypath" else f"{{M}}{P6[i]} Parry {{B}}"
    if s == "Orientation-raypath":
        return f"PC–col 35 {['upper', 'lower'][i]}" if kind == "22" else ("PC" if kind == "46" else "glow") + f"–{CODE[o]} {RAY[o][i]}"
    if s == "Descriptive":
        if kind == "46": return f"{{O}}{{M}}{KINDS[i]} " + ("{E}" if i < 2 else "{H}") + "{S}"
        if kind == "22": return f"{{M}}{['upper', 'lower'][i]} {{R}}"
        return f"{{O}}{{I}} {KINDS[i]} {{C}}{{S}}"
    tag = LET[i] if s == "Alphabets" else NUM[i]
    if kind == "46": return f"{{O}}{{M}}pole {{K}} {tag}{{X}}{{S}}"
    if kind == "22": return f"{{M}}22° pole circle {tag}"
    return f"{{O}}{{I}} pole {{C}} {tag}{{S}}"
FAM = {"46": "{F}MS pole {P}", "22": "{Q}", "int": "{F}{I} pole {C}s", "par": "{M}Parry {B}s"}

PBR = " Its Parry doppelgängers are Parry Bravais circles: upper vex Parry Bravais circle."
HX = " The horizon ones stay \"ext\" until someone observes them."
# name (= choice in the pole arcs workbook), zenith/nadir phrase, MS dropped on zenith/nadir, horizon phrase, 22° circle, letter word, letter suffix, family words 46, family 22, idea, strengths, weaknesses
EXT = [
 ("ext", "arc ext", False, "arc ext", "22° circle", "arc", " ext", "arc extensions", "MS 22° pole circles",
  "The circle is seen as the extension of the zenith arc, as with the single crystals: plate zenith arc ext, plate MS zenith arc ext. The 22° circles extend no arc, so they are circles.",
  "One word for what an observer sees in all cases: the zenith arc going on around the zenith.", "It is more than an extension: the circle runs under the zenith arc too."),
 ("circle", "circle", False, "circle", "22° circle", "circle", "", "circles", "MS 22° pole circles",
  "Extensions and multiple-scattering rings are all circles: plate zenith circle, plate MS zenith circle.",
  "The most even scheme: one word for zenith, nadir, horizon and 22° alike, with no person's name.", "Among the single crystals the Parry-orientation one is far from a full circle (see the pole arcs workbook). Here all of them are full circles."),
 ("Kern", "Kern arc", False, "arc ext", "Bravais circle", None, None, "arc extensions", "Bravais circles",
  "The traditional name everywhere: plate MS zenith Kern arc. The 22° circle is Bravais's." + PBR + HX, "The name observers already use.", "Kern's claim is disputed."),
 ("Dufay", "Dufay arc", False, "arc ext", "Bravais circle", None, None, "arc extensions", "Bravais circles",
  "Dufay everywhere: plate MS zenith Dufay arc. The 22° circle is Bravais's." + PBR + HX, "Gives the name to the observer with the better claim to the extension.", "Unfamiliar to most observers."),
 ("Barwick", "Barwick arc", False, "arc ext", "Bravais circle", None, None, "arc extensions", "Bravais circles",
  "Barwick everywhere, for the single-crystal extensions too, so MS has to stay: plate MS zenith Barwick arc. The 22° circle is Bravais's." + PBR + HX, "What Barwick saw at Denver in 1876 was this halo, and it is the most reliable observation of it until Saskatoon 1970.", "The name no longer says multiple scattering by itself."),
 ("Dufay, Kern, Barwick", "Barwick arc", True, "arc ext", "Bravais circle", None, None, "arc extensions", "Bravais circles",
  "A person for each way of making it: zenith Dufay arc (plate), zenith Kern arc (Parry), zenith Barwick arc (multiple scattering), upper Bravais circle (22°). Barwick says multiple scattering, so MS is not needed, but the orientation word stays, as plate and Parry crystals both make a Barwick arc. Where there is multiple scattering, the single-crystal arc is there too, and the two together can be called Dufay-Barwick." + PBR + HX,
  "The same form for all three persons, and the names can be joined: Dufay-Barwick.", "Four persons to learn, and the names mean nothing to a newcomer."),
]
LETTER_EXT = [0, 1]
INT = [   # word, arc or circle after it
 ("integrated", "arc", "The horizon glow makes endless zenith arcs, one for each point around the horizon, and they are integrated together: integrated zenith arc. The glow below the horizon, such as snowy ground, adds its flip nadir arcs at the same place. In the letter schemes the zenith arc is pole arc A, so it is the integrated pole arc A.",
  "The name observers use (Log code IZA).", "Rests on the glow theory, and what is seen is a circle rather than an arc."),
 ("fixed", "circle", "It stays at 58° whatever the light elevation: fixed zenith circle, fixed pole circle A.",
  "Says what sets it apart in the sky, and holds whichever source turns out right.", "Not in use, and needs the explanation \"fixed in elevation\"."),
]

def render(t, h, w, e, g=0):
    o, kind, i = h
    _, E, nomsz, H, R, K, X, P, Q = EXT[e][:9]
    F, O, S = WORDING[w][1][o] if o in "PL" else ("", "", "")
    M = "" if (nomsz and "{E}" in t) or R == "Bravais circle" and ("{R}" in t or "{B}" in t) else "MS "
    B = "Bravais circle" if R == "Bravais circle" else "circle"
    for a, b in (("F", F), ("O", O), ("S", S), ("M", M), ("E", E), ("H", H), ("R", R), ("B", B), ("K", K or ""), ("X", X or ""), ("P", P), ("Q", Q), ("I", INT[g][0]), ("C", INT[g][1])): t = t.replace("{" + a + "}", b)
    return t

def made(h, flip):
    o, kind, i = h
    if kind == "22": return ("flip " if flip else "") + "parhelic circle–tangent arc"
    if kind == "par":
        n = P6[i]; m = ("lower" if n[0] == "u" else "upper") + n[5:]
        return f"flip parhelic circle–{m} Parry arc" if flip else f"parhelic circle–{n} Parry arc"
    arc = lambda n: f"{'plate' if o == 'L' else 'Parry'} {n} arc"
    if kind == "int": return f"glow above the horizon–{arc(KINDS[i])}, glow below it–flip {arc(KINDS[1 - i])}" if i == 0 else f"glow below the horizon–{arc(KINDS[i])}, glow above it–flip {arc(KINDS[1 - i])}"
    return f"parhelic circle–flip {arc(KINDS[i])}, or flip parhelic circle–{arc(KINDS[FPAIR[i]])}" if flip else "parhelic circle–" + arc(KINDS[i])
def ray(h, flip):
    o, kind, i = h
    if kind == "22": return "35"
    if kind == "par": return g.ARCS[P6[i] if not flip else ("lower" if P6[i][0] == "u" else "upper") + P6[i][5:]][0]
    if kind == "int": return RAY[o][i] + "," + FRAY[o][1 - i]
    if not flip: return RAY[o][i]
    return FRAY[o][i] + (f",{RAY[o][FPAIR[i]]}" if kind == "46" else "")
def plight(i): a, b = g.pair(lambda h: h, lambda h: g.arc(P6[i], h))[:2]; return f"{round(a)}…{round(b):+d}".replace("…+0", "…0").replace("-0…", "0…")
def light(h): return plight(h[2]) if h[1] == "par" else LIGHT[h[2]] if h[1] == "46" else "all" if h[1] == "22" else "any, if the glow is there"
def where(h, flip):
    o, kind, i = h
    if kind == "par":
        if flip: return f"mirror image of the {P6[i]} circle in the horizon"
        e = [(t, g.arc(P6[i], t)) for t in (-60, -20, -10, 10, 20, 40, 60)]
        return f"at the height of the {P6[i]} Parry arc: " + ", ".join(f"{v:+.0f} at light {t:+d}" for t, v in e if v is not None)
    if kind == "46": return FWHERE[i] if flip else WHERE[i]
    if kind == "22": return f"mirror image of the {['upper', 'lower'][i]} circle in the horizon" if flip else ["22° above the light source (past the zenith from +68)", "22° below the light source (past the nadir from -68)"][i]
    return ("+58" if (i == 0) != flip else "-58") + ", whatever the light elevation"

TEXT = {
 "Descriptive": ("The words of the pole arcs, in the same order, with MS after the orientation word: plate zenith circle, plate MS zenith circle. The 22° circles are upper and lower, never zenith or nadir: which side of the horizon they lie on depends on the light elevation.",
   "Follows the reader's choice for the single-crystal arcs, so nothing new has to be chosen.", "The longest names, and MS has to be explained: write \"multiple-scattering\" the first time.", "\"flip\" before the whole name: flip plate MS zenith circle."),
 "Alphabets": ("Letters as in the pole arcs: A zenith, B nadir, C upper horizon, D lower horizon. Of the 22° circles A is the upper and B the lower.",
   "Short, and in step with the pole arcs.", "A and B are used again for the 22° and integrated ones, so those words have to stay in the name.", "Holds: flip plate MS pole circle A."),
 "Alphas & nums": ("A letter for the MIR pair and a number for its two members, 1 the upper: plate MS pole circle A1 and A2 (zenith, nadir), B1 and B2 (upper, lower horizon).",
   "In step with the pole arcs and compact.", "As in Alphabets, 22° or integrated has to stay in the name.", "Holds: flip plate MS pole circle A1."),
 "Orientation-raypath": ("The source halo, then the orientation and raypath of the crystal that makes the pole arc: PC–pla 13 is the parhelic circle (PC) taken through raypath 13 in plate crystals, PC–Par 31 the same in Parry crystals. This is the \"zenith arc–parhelic circle\" idea of Marko's table in code. The two halos can come in either order, because the parhelic circle only turns light around the vertical and leaves its elevation alone.",
   "Says exactly how the circle is made, tells plate and Parry apart by itself, and will name every other multiple-scattering halo too (44° parhelion, 44° tangent arc, Borlänge arc), where the order does matter.", "A code. The two 22° circles share one raypath, so they need \"upper\" and \"lower\" after it.", "\"flip\" before the parent's code: flip PC–pla 13."),
}

TABLE = [   # row in Marko's table, idea, verdict, why
 ("1", "circle for everything", "Kept: option \"circle\"", "Works in all columns. The integrated one keeps the name observers use, integrated zenith arc."),
 ("2", "arc extension", "Kept: option \"ext\"", "Works for the 46° columns. The 22° circles extend nothing (Marko's ** note), so they are circles."),
 ("3", "a person for each halo", "Kept: option \"Dufay, Kern, Barwick\"", "Bravais goes with it for the 22° circles. The integrated zenith arc gets no person (see below)."),
 ("not in the table", "Barwick everywhere", "Added", "Marko, 23 Dec 2026: beside all-Kern and all-Dufay there is all-Barwick."),
 ("4", "Kern everywhere", "Kept: option \"Kern\"", "The same choice exists in the pole arcs workbook."),
 ("5", "Dufay everywhere", "Kept: option \"Dufay\"", "The same choice exists in the pole arcs workbook."),
 ("6", "zenith parhelic circle", "Left out", "As Marko's note says, it names only one of the two orders, and a single plate crystal makes the parhelic circle. It also has no form for the single-crystal extensions."),
 ("7", "zenith arc – parhelic circle", "Kept as the code scheme and the Made by column", "It describes how the circle is made rather than names it, and has no form for the single-crystal extensions. Ji Yun likewise names other multiple-scattering halos by both halos on The Halo Vault (Jan 2026: \"22° Parhelia of the 22° Column Arc\")."),
 ("8", "pole circle A/B/C/D", "Kept: Alphabets, with an Alphas & nums twin", "Works in all columns."),
 ("8, H16–H17", "integrated or fixed pole circle", "Kept: Option - integrated", "Fixed pole circle as in the table; integrated pole arc A, to go with integrated zenith arc."),
 ("8, H16–H17", "58° pole circle", "Left out", "In \"22° circle\" the number is the distance from the light source; in \"58° circle\" it would be the height above the horizon. The two cannot stand side by side."),
 ("9, H9", "Henriksson-Li, Lefaudeux-Ji circle", "Left out", "Two competing pairs of names for one halo whose explanation is still open. The note under the table speaks of three first observers but the name has two; the older table also had Jensen."),
 ("20, H20", "integrated upper/lower horizon arc", "Left out: cannot exist", "The horizon arcs need light from beyond 58° elevation (raypaths 31 and 32 in plate crystals). A glow at the horizon sends no light through them."),
 ("heading", "secondary", "Left out", "Already dropped from the rows of the newer table. It reads as second in rank rather than as two crystals."),
 ("multi-scattering columns", "one name for plate and Parry", "Split in two", "Orientation doppelgängers are separate halos (Marko, 22 Dec 2026), so the orientation word is added: plate MS zenith circle, Tape MS zenith circle."),
 ("12, E12", "plate zenith/nadir Dufay arc in the Parry/Tape column", "Typing slip", "Should be Parry/Tape zenith/nadir Dufay arc."),
 ("25, D25–F25", "Kern in the Dufay block", "Typing slip", "Should be Dufay, as in row 12."),
 ("4, E4", "plate horizontal circles in the Parry/Tape heading", "Typing slip", "Should be Parry/Tape."),
 ("20 and 29", "lower/upper horizon, pole arc C/D", "Order differs", "Read in order, C would be the lower horizon arc. The pole arcs workbook has C = upper, D = lower (the upper arc first), and that is followed here."),
]

def head(ws, hs):
    for c, h in enumerate(hs, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
def put(ws, r, vals):
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v); c.font = N9; c.alignment = WRAP
def widths(ws, ws_):
    for k, w in enumerate(ws_): ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w

def main():
    wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
    ws = wb.create_sheet("MS pole circles"); pv = wb.create_sheet("Preview"); sc = wb.create_sheet("Schemes")
    oe = wb.create_sheet("Option - extension name"); og = wb.create_sheet("Option - integrated"); tb = wb.create_sheet("From Marko's table")
    ROWS = [(850 + k, h, False) for k, h in enumerate(HALOS)] + [(870 + k, h, True) for k, h in enumerate(HALOS) if h[1] != "int"]     # the integrated arcs have no flips: glow above and below the horizon makes both at once
    ORI = {"P": "Parry", "L": "plate", "C": "column", "Y": "Parry"}
    head(ws, ["code"] + [HDR[s] for s in SCHEMES] + ["Made by", "Crystal of the pole arc", "Raypath in it", "Light elevation", "Where the circle lies (elevation)", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code", "Flip of"])
    for k, (code, h, flip) in enumerate(ROWS):
        f = "flip " if flip else ""
        put(ws, k + 2, [code] + [f + template(s, h) for s in SCHEMES] + [made(h, flip), ORI[h[0]], ray(h, flip), light(h), where(h, flip), None if flip else OBS.get(h), "MS POLE CIRCLES", f + FAM[h[1]],
                        "Horizon glow" if h[1] == "int" else "Multiple scattering", "yes", "M", None if flip else LOG.get(h), code - 20 if flip else None])
        ws.cell(k + 2, 8).number_format = "@"
    widths(ws, [7, 34, 30, 30, 24, 46, 11, 10, 14, 40, 11, 18, 26, 20, 6, 6, 9, 8]); ws.freeze_panes = "B2"
    head(sc, ["Column header (exactly as in the group tab)", "Naming group", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
    for k, s in enumerate(SCHEMES): put(sc, k + 2, [HDR[s], "Pole arcs", s, *TEXT[s], ME])
    widths(sc, (44, 12, 20, 70, 44, 40, 34, 16))
    PL, PA, C22 = ("L", "46", 0), ("P", "46", 0), ("C", "22", 0)
    head(oe, ["Option (as chosen in the pole arcs workbook)", "plate, zenith", "Parry, zenith (Tape wording)", "plate, upper horizon", "22°", "22°, upper vex Parry", "Letter schemes", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    for k, x in enumerate(EXT):
        ex = lambda s, h: render(template(s, h), h, 0, k)
        put(oe, k + 2, [x[0], ex("Descriptive", PL), ex("Descriptive", PA), ex("Descriptive", ("L", "46", 2)), ex("Descriptive", C22), ex("Descriptive", ("Y", "par", P6.index("upper vex"))),
                        ex("Alphabets", PL) if k in LETTER_EXT else "— (persons' names are not used with letters)", *x[9:12], ME])
    widths(oe, (28, 24, 24, 28, 22, 30, 24, 64, 44, 44, 16))
    head(og, ["Option", "plate, Tape wording", "Parry, Tape wording", "plate, orientation in parentheses", "Letter schemes", "Idea", "Strengths", "Weaknesses", "Proposed by"])
    for k, x in enumerate(INT):
        a, b = ("L", "int", 0), ("P", "int", 0)
        put(og, k + 2, [x[0], render(template("Descriptive", a), a, 0, 0, k), render(template("Descriptive", b), b, 0, 0, k), render(template("Descriptive", a), a, 3, 0, k), render(template("Alphabets", a), a, 0, 0, k), *x[2:5], ME])
    widths(og, (14, 28, 28, 30, 28, 60, 44, 44, 16))
    head(tb, ["Row in Marko's table", "Idea or cell", "What became of it", "Why"])
    for k, x in enumerate(TABLE): put(tb, k + 2, x)
    widths(tb, (22, 44, 40, 100))
    W = range(len(WORDING))
    combos = [("Descriptive", w, e) for w in W for e in range(len(EXT))] + [(s, w, e) for s in ("Alphabets", "Alphas & nums") for w in W for e in LETTER_EXT] + [("Orientation-raypath", 0, 0)]
    head(pv, ["code"] + [s if s == "Orientation-raypath" else f"{s} · {WORDING[w][0]} · {EXT[e][0]}" for s, w, e in combos])
    for k, (code, h, flip) in enumerate(ROWS):
        pv.cell(k + 2, 1, code).font = N9
        for j, (s, w, e) in enumerate(combos): pv.cell(k + 2, 2 + j, render(ws.cell(k + 2, 2 + SCHEMES.index(s)).value, h, w, e)).font = N9
    fr = len(ROWS) + 3
    pv.cell(fr, 1, "Family headings").font = B9
    for k, (code, h, flip) in enumerate(ROWS):
        pv.cell(fr + 1 + k, 1, code).font = N9
        for j, (s, w, e) in enumerate(combos[:-1]): pv.cell(fr + 1 + k, 2 + j, render(ws.cell(k + 2, 13).value, h, w, e)).font = N9
    for r in range(1, len(ROWS) + 2):
        for c in range(1, len(combos) + 2): pv.cell(r, c).fill = GREY
    widths(pv, [15] + [34] * len(combos)); pv.freeze_panes = "B2"
    lines = ["How this workbook is laid out",
     "• The third table of the Pole arcs naming group, after the pole arcs and the flip pole arcs. The reader's scheme, wording (Tape, Parry, …) and extension name chosen there carry over here.",
     "• What is in it: circles around the zenith and nadir. (1) MS pole circles: the parhelic circle's light passes through the 90° wedge that makes the zenith, nadir and horizon arcs. (2) MS 22° pole circles, or Bravais circles: the parhelic circle and the tangent arc of column crystals. (3) The integrated zenith and nadir arcs: a glow around the horizon and the zenith or nadir arc. (4) The Parry doppelgängers of the Bravais circle: the parhelic circle and the six Parry arcs, with descriptive names in all the schemes. They are called Parry Bravais circles in the options that use persons' names. Codes 850–869 (placeholders), the flips of (1), (2) and (4) 870–889.",
     "• Preview shows the finished names side by side: start there. It is generated, so changes go into the MS pole circles tab or the Option tabs. It uses \"integrated\"; the names with \"fixed\" are in Option - integrated.",
     "• Plate and Parry orientation have their own rows: orientation doppelgängers are separate halos. The orientation word tells which crystal makes the pole arc; the parhelic circle may come from any crystal. The trace uses one refractive index (n = 1.31) and puts the two at the same elevation; birefringence shifts them slightly apart (Marko).",
     "• The names are templates with slots: {O} and {S} = orientation word before or after the name, {F} = the family word, {M} = MS, {E} = zenith and nadir phrase, {H} = horizon phrase, {R} = the 22° circle, {B} = circle or Bravais circle after a Parry arc, {I} = integrated or fixed, {C} = arc or circle after it, {K} and {X} = word and suffix in the letter schemes, {P} and {Q} = last words of the family names.",
     "• Elevations by Claude from a direction-only trace. The integrated zenith arc is at 57.8° for a glow right at the horizon and at 59.8° for one 10° up or down: the zenith arc hardly moves while the light is near the horizon, so the glow gathers into a narrow ring. For a glow of even brightness from 10° below to 10° above the horizon, the flip nadir arcs (213) bring almost half of the light. The MS zenith circle is at the same place when the light is at the horizon and 2° higher when it is at 10°, so the two can be told apart only with the light above roughly 10°.",
     "• From Marko's table lists what became of each row of the table Pole arcs Pole circles, with the slips found in it.",
     STATUS, "• The raypath column is formatted as text."]
    for r, t in enumerate(lines, 1):
        c = lg.cell(r, 1, t); c.font = B9 if r == 1 else N9; c.alignment = WRAP
    lg.column_dimensions["A"].width = 140
    wb.save(OUT); print("built")

if __name__ == "__main__": main()
