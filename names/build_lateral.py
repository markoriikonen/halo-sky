"""46° lateral arcs of column crystals: helic (mother) arcs, their extensions, and the anthelic arcs and extensions (a basal reflection added).
Reader options: hemisphere words (helic/anthelic or front/rear), the mother word written or left out, 46°/no 46°/latarc form, extension/ext."""
import sys, itertools
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from hierarchy_text import STATUS, HIER

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
GREY = PatternFill("solid", fgColor="F2F2F2")
OUT = "/home/claude/names/"

# (kind, lat, ext, raypaths, observed)   kind: helic / anthelic; lat: supra / infra
ARCS = [
 ("helic", "supra", False, ["31"], True), ("helic", "infra", False, ["13"], True),
 ("helic", "supra", True, ["351", "361"], True), ("helic", "infra", True, ["135", "136"], True),
 ("anthelic", "supra", False, ["312"], False), ("anthelic", "infra", False, ["123"], False),
 ("anthelic", "supra", True, ["3152", "3162", "31562", "31572", "31642"], True),
 ("anthelic", "infra", True, ["1235", "1236", "12346", "12357", "12358"], True),
]
# check: every anthelic raypath is a helic one with the basal reflection inserted second (31 -> 312, 351 -> 3152, 13 -> 123, 135 -> 1235)
def add_basal(rp): return rp[0] + ("1" if rp[0] != "1" else "2") + rp[1:-1] + ("2" if rp[-1] == "1" else rp[-1]) if rp[0] != "1" else rp[0] + "2" + rp[1:]
assert add_basal("31") == "312" and add_basal("351") == "3152" and add_basal("361") == "3162"
assert add_basal("13") == "123" and add_basal("135") == "1235" and add_basal("136") == "1236"

def name(kind, lat, ext):
    word = "{H}" if kind == "helic" else "{AN}"
    return f"{word}{{R}}{{{lat.upper()}}}" + ("{X}" if ext else "")
def rp_name(kind, lat, ext, rps):
    main = rps[:2] if ext else rps[:1]
    return "col " + ",".join(main)
OPT = {
 "W": [("helic, anthelic", ("helic ", "anthelic ")), ("front, rear", ("front ", "rear "))],
 "M": [("mother word left out", False), ("mother word written", True)],
 "F": [("46° supralateral arc", ("46° ", "supralateral arc", "infralateral arc")), ("supralateral arc", ("", "supralateral arc", "infralateral arc")), ("supralatarc", ("", "supralatarc", "infralatarc"))],
 "X": [("extension", " extension"), ("ext", " ext")],
}
def render(t, w=0, m=0, f=0, x=0):
    hw, aw = OPT["W"][w][1]; r, s, i = OPT["F"][f][1]
    return (t.replace("{H}", hw if OPT["M"][m][1] else "").replace("{AN}", aw).replace("{R}", r)
             .replace("{SUPRA}", s).replace("{INFRA}", i).replace("{X}", OPT["X"][x][1]))
SCHEMES = ["Hemisphere & lateral arc", "Orientation-raypath"]
HDR = ["46° lateral - hemisphere,lateral arc", "46° lateral - orientation,raypath"]
TEXT = {
 "Hemisphere & lateral arc": (
  "The 46° supralateral and infralateral arcs of column crystals and their extensions, and the same arcs with a basal reflection added, which carries the light to the anthelic side: anthelic 46° supralateral arc (312), anthelic 46° supralateral arc extension. "
  "Each anthelic raypath is the helic one with the basal reflection inserted second (31 → 312, 351 → 3152). The mother arcs keep their usual names; the hemisphere word in front of them is optional: (helic) 46° supralateral arc.",
  "Keeps the established names of the observed arcs, and the hemisphere word says on which side of the sky each set lies. The options give the short forms observers use.",
  "Long for the anthelic extensions (anthelic 46° supralateral arc extension), and the mother arcs are unmarked while the anthelic ones are marked."),
 "Orientation-raypath": (
  "The orientation code and the raypath: col 31, col 13; the extensions with their two raypaths, col 351,361. The anthelic ones insert the basal reflection second: col 312, col 3152,3162. "
  "The anthelic extensions also have three raypaths with two prism reflections (31562, 31572, 31642 and 12346, 12357, 12358), listed in the Raypath column.",
  "Exact, and shows the basal reflection that makes an arc anthelic.",
  "A code rather than a name; the anthelic extension names give only the two main raypaths of five."),
}
NOFLIP = "No flip arcs in column orientation: the crystal turns freely about its horizontal c-axis."
OPTS = [
 ("Hemisphere words", [("helic, anthelic", "The words of the kaleidoscopic arcs: the helic set lies on the light source's side, the anthelic set on the opposite side.", "Familiar from the helic and anthelic arcs.", "Anthelic may suggest that the arcs run through the anthelion."),
                       ("front, rear", "Tape and Können's hemispheres, as for the diffuse arcs: rear 46° supralateral arc extension.", "Says only which half of the sky, and matches the diffuse arcs.", "New for these arcs.")]),
 ("Mother word", [("left out", "As observers say it: 46° supralateral arc.", "Short and established.", "The mother arcs are unmarked while the anthelic ones are marked."),
                  ("written", "The hemisphere word written in for the mother arcs too: helic 46° supralateral arc.", "Symmetric with the anthelic arcs.", "Longer, and not in use.")]),
 ("Radius and form", [("46° supralateral arc", "The full name.", "Established, and ties the arcs to the 46° halo.", "Long."),
                      ("supralateral arc", "46° dropped, as is usual: there are no other supralateral or infralateral arcs.", "Shorter, and how observers speak.", "Loses the tie to the 46° halo."),
                      ("supralatarc", "One word, as in Tape's tanarc (Streetlight Halos): anthelic supralatarc extension.", "The shortest.", "Unfamiliar to most readers.")]),
 ("Extension word", [("extension", "The full word: 46° supralateral arc extension.", "A proper word.", "Long in long names."),
                     ("ext", "The short form: 46° supralateral arc ext.", "Keeps long names shorter.", "An abbreviation rather than a word.")]),
]

wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
ws = wb.create_sheet("46° lateral arcs"); sc = wb.create_sheet("Schemes"); op = wb.create_sheet("Options"); pv = wb.create_sheet("Preview")
heads = ["code"] + HDR + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark"]
for c, h in enumerate(heads, 1):
    cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
FAM = {("helic", False): "46° lateral arcs", ("helic", True): "46° lateral arc extensions", ("anthelic", False): "anthelic 46° lateral arcs", ("anthelic", True): "anthelic 46° lateral arc extensions"}
stored = []
for k, (kind, lat, ext, rps, obs) in enumerate(ARCS):
    nm = [name(kind, lat, ext), rp_name(kind, lat, ext, rps)]; stored.append(nm)
    vals = [830 + k, *nm, ",".join(rps), "x" if obs else None, "46° LATERAL ARCS", FAM[(kind, ext)], "Column orientation", None if kind == "helic" and not ext else "yes", None]
    for j, v in enumerate(vals):
        cell = ws.cell(k + 2, j + 1, v); cell.font = N9
        if heads[j] == "Raypath": cell.number_format = "@"
for k, w in enumerate([7, 34, 24, 34, 11, 18, 32, 18, 6, 6]):
    ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
ws.freeze_panes = "B2"
for c, h in enumerate(["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"], 1):
    cell = sc.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for s, nm in enumerate(SCHEMES):
    for j, v in enumerate([HDR[s], "46° lateral arcs", None, None, nm, *TEXT[nm], NOFLIP, ME], 1):
        cell = sc.cell(s + 2, j, v); cell.font = N9; cell.alignment = WRAP
for col, w in zip("ABCDEFGHIJ", (34, 14, 8, 8, 22, 75, 40, 40, 30, 16)): sc.column_dimensions[col].width = w
for c, h in enumerate(["Choice", "Option", "Idea", "Strengths", "Weaknesses", "Proposed by"], 1):
    cell = op.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
r = 2
for ch, opts in OPTS:
    for o in opts:
        for j, v in enumerate([ch, *o, ME], 1):
            cell = op.cell(r, j, v); cell.font = N9; cell.alignment = WRAP
        r += 1
for col, w in zip("ABCDEF", (16, 20, 60, 34, 34, 16)): op.column_dimensions[col].width = w
combos = list(itertools.product(range(2), range(2), range(3), range(2)))
def lab(w, m, f, x): return f"{OPT['W'][w][0]} · {OPT['M'][m][0]} · {OPT['F'][f][0]} · {OPT['X'][x][0]}"
pheads = ["code"] + [lab(*c) for c in combos] + ["Orientation-raypath"]
for c, h in enumerate(pheads, 1):
    cell = pv.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for k, nm in enumerate(stored):
    pv.cell(k + 2, 1, 830 + k).font = N9
    for j, cmb in enumerate(combos):
        pv.cell(k + 2, 2 + j, render(nm[0], *cmb)).font = N9
    pv.cell(k + 2, 2 + len(combos), nm[1]).font = N9
for c in range(1, len(pheads) + 1):
    pv.column_dimensions[pv.cell(1, c).column_letter].width = 7 if c == 1 else 32
    for rr in range(1, len(stored) + 2): pv.cell(rr, c).fill = GREY
pv.freeze_panes = "B2"
lines = ["How this workbook is laid out",
 "• Group: 46° lateral arcs (column orientation), codes 830–837 (placeholders). Four families: 46° lateral arcs, 46° lateral arc extensions, anthelic 46° lateral arcs and anthelic 46° lateral arc extensions; family headings follow the reader's options.",
 "• Names are stored with slots filled from the reader's options (Options tab): {H} = the mother arcs' hemisphere word or nothing; {AN} = anthelic or rear; {R} = 46° or nothing; {SUPRA} and {INFRA} = supralateral arc or supralatarc (latarc forms drop 46°); {X} = extension or ext. Preview shows all 24 combinations, generated: look, don't edit.",
 "• An anthelic raypath is the helic one with a basal reflection inserted second: 31 → 312, 13 → 123, 351 → 3152, 361 → 3162, 135 → 1235, 136 → 1236. "
 "The anthelic extensions are what the Ounasvaara arc extensions (→ 3152, 1235), the anti-Tape arcs (→ 3162, 1236) and their flip arcs (→ 31562, 31572, 31642 and 12346, 12357, 12358) become in column orientation, where all prism faces are alike; the flip Ounasvaara extensions and flip anti-Tape arcs fall into the same three classes there. "
 "The adjacent-face raypaths (3142, 1234) are left out as negligible, as for the Ounasvaara arcs.",
 "• Observation status: the 46° supralateral and infralateral arcs and their extensions, and the anthelic extensions, are observed; the anthelic mother arcs (312, 123) are difficult to form and unobserved.",
 *HIER, STATUS, "• The Raypath column is formatted as text."]
for rr, t in enumerate(lines, 1): lg.cell(rr, 1, t).font = B9 if rr == 1 else N9
lg.column_dimensions["A"].width = 140
wb.save(OUT + "halo_names_46_lateral_arcs.xlsx")
for k, nm in enumerate(stored): print(830 + k, render(nm[0]), "|", render(nm[0], 1, 1, 2, 1), "|", nm[1], "|", ",".join(ARCS[k][3]))
