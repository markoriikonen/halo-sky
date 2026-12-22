import copy
from openpyxl import load_workbook
from openpyxl.styles import PatternFill, Alignment, Font
from openpyxl.comments import Comment

SRC = "/home/claude/names/in/mod.xlsx"
OUT = "/home/claude/names/halo_names_odd_radius_plate_arcs_schemes.xlsx"
wb = load_workbook(SRC)
ws = wb["Odd radius plate arcs"]
GROUP = "Odd radius plate arcs"
YELLOW = PatternFill("solid", fgColor="FFFF00")
ME = "Marko Riikonen"

def row_of(code):
    for r in range(2, ws.max_row + 1):
        if ws.cell(r, 1).value == code:
            return r
    raise KeyError(code)

# 1. headers for the plate and parhelia copies, from their plate-arc originals
SRC_COLS = [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 14]      # col 11 (orientation-raypath) has no copies
FAMILIES = [("plate arcs", "OR pla - ", None), ("plates", "OR plate - ", 15), ("parhelia", "OR parh - ", 27)]
for fam, prefix, start in FAMILIES[1:]:
    for k, c in enumerate(range(start, start + 12)):
        h = ws.cell(1, SRC_COLS[k]).value
        assert h.startswith("OR pla - ")
        cell = ws.cell(1, c)
        cell.value = prefix + h[len("OR pla - "):]
        src = ws.cell(1, SRC_COLS[k])
        cell.font = copy.copy(src.font); cell.alignment = copy.copy(src.alignment); cell.border = copy.copy(src.border)

# 2. explanations, one per plate-arc scheme; {cNNN} is the name of halo NNN in that row's own column,
#    so the plates and parhelia rows quote their own names
T = {
 2: ("Reverse raypaths have different letter",
     "Upper or lower says on which side of the light source the arc lies; the letter tells the raypath's direction. The two arcs of a MIR pair share a letter ({c300}, 13-6, and {c301}, 23-6), and the reverse raypaths take the other letter ({c302}, 3-16). Radii with one arc on each side (20°, 35°) need no letter. The 23° arcs take shallowcave and deepcave in place of the letters ({c314}, {c317}).",
     "Each part of the name carries one fact, and a MIR pair is easy to spot because its arcs share a letter.",
     "The letters must be learnt: nothing in A or B says which face the light enters. The 23° arcs break the letter pattern."),
 3: ("Common arcs A",
     "Upper or lower, and on each side the more often observed arc gets A: {c300} (13-6) and {c303} (3-26). The rarer ones get B: {c302} and {c301}. The 23° arcs take shallowcave and deepcave, as in the reverse-raypath version.",
     "The arcs observers actually meet get A, so the most used names are also the simplest-looking.",
     "Upper A and lower A are different kinds of raypath, so the letters hide the MIR pairs. The names rest on today's observation record, which may change."),
 4: ("Observability ranking",
     "No upper or lower: the arcs of each radius get letters in order of how often they have been observed, A the most common. For 9°: {c300} is 13-6, {c303} 3-26, {c301} 23-6 and {c302} 3-16.",
     "Short, and the letter tells at once how rare an arc is.",
     "The name says nothing about the arc's place in the sky or its raypath. The same letter means different raypaths at different radii, and new observations could reorder the letters."),
 5: ("Raypath rotation",
     "No upper or lower: A to D follow the raypaths in the same order as A1, B1, A2, B2 in Alphas & nums. For 9°: {c300} (13-6), {c302} (3-16), {c301} (23-6), {c303} (3-26).",
     "The same letter marks the same kind of raypath at every radius.",
     "The letters must be learnt, and the name says nothing about where the arc lies in the sky."),
 6: ("Successive letter MIR pairs",
     "No upper or lower: the two arcs of a MIR pair get successive letters, A and B ({c300}, {c301}), then C and D ({c302}, {c303}). Which pair comes first and the order within a pair are choices; this is one of several possible versions.",
     "The MIR pairing behind the whole nomenclature shows directly in the letters.",
     "Sky position is not in the name, and the letter order is a convention to be learnt."),
 7: ("Sky position & entry face",
     "Upper or lower, and the kind of face where the light enters the crystal: pyramid, prism or basal ({c300}, 13-6; {c302}, 3-16; {c314}, 1-23). The 18° arcs, which have no upper and lower, name the entering pyramid instead ({c312}). The 20° and 35° arcs need only upper and lower.",
     "Readable without a key by anyone who knows the crystal faces, and one rule covers every radius.",
     "Long names, and the entry face is a detail of the crystal that observers cannot see."),
 8: ("Sky position & exit face",
     "As the entry-face version, but naming the face where the light leaves the crystal ({c300}, 13-6; {c302}, 3-16). The 18° arcs name the exiting pyramid ({c312}).",
     "As readable as the entry-face version; the face the light leaves through may feel the more natural one to name.",
     "Long names, and like the entry face, the exit face is invisible to observers."),
 9: ("Face entry-exit vers 1",
     "No upper or lower: the name tells which top or bottom face (pyramid or basal) the light uses, and whether it enters or leaves there ({c300}, 13-6; {c302}, 3-16). Arcs that stay within one pyramid need no entry or exit ({c308}). Where both faces are top or bottom faces (23°), the entry face is named ({c314}).",
     "Describes the raypath directly, independent of where the arc falls in the sky.",
     "Long, and the reader has to translate top and bottom faces into a place in the sky."),
 10: ("Face entry-exit vers 2",
     "As version 1, except that the 23° arcs always name their basal face, whether the light enters or leaves through it ({c314}, 1-23; {c316}, 13-2), and the 18° arcs name the exit pyramid ({c312}).",
     "The basal-face arcs at 23° read as one set.",
     "As long as version 1, with more rules to remember."),
 11: ("Orientation-raypath",
     "The crystal orientation and the raypath in Tape's face numbering, as written in ray-tracing work: {c300}.",
     "Exact and unambiguous, and it extends to any arc without new words.",
     "A code rather than a name: it has to be decoded, and it says nothing about where to look in the sky."),
 12: ("Alphas & nums",
     "A letter and a number: the two arcs of a MIR pair share the letter and are told apart by 1 and 2 ({c300}, 13-6; {c301}, 23-6). The reverse raypaths take the next letter ({c302}, 3-16). Radii with a single pair (18°, 20°, 35°) use only the number ({c308}).",
     "Compact, and one pattern covers every radius; the MIR pairs show in the shared letter.",
     "Neither the letter nor the number means anything by itself, and sky position is not in the name."),
 13: ("Primary-secondary",
     "Upper or lower, and on each side the more prominent, more often seen arc is primary and the other secondary: {c300} (13-6), {c302} (3-16). The 18° arcs are primary and secondary only; the 20° and 35° arcs need only upper and lower.",
     "Words instead of letters, and they tell which arc to expect first.",
     "Rests on the observation record, which may change. The words may suggest a raypath difference like the one between the primary and secondary rainbow."),
 14: ("Primary-secondary, shallowcave-deepcave",
     "As Primary-secondary, but the 23° arcs are named shallowcave and deepcave ({c314}, {c316}).",
     "Ties the 23° arcs to the shallowcave–deepcave naming of the Parry arcs.",
     "Two naming principles in one scheme."),
}
# drafts that rest on my reading of the names rather than on Marko's stated idea: highlighted for checking
CHECK = {
 (5, "idea"): "Claude: I couldn't tell what 'rotation' refers to, so this describes only the letter order as it stands in the table. Please put the idea in your own words.",
 (10, "idea"): "Claude: written from the names as they stand. For the 18° arcs see the flagged cells in the group tab: the exit pyramids look swapped.",
 (14, "strengths"): "Claude: is the link to the Parry arcs the reason for using shallowcave/deepcave here? If there is a better reason (e.g. the arcs' shape), replace this.",
}

def fill_names(text, col):
    import re
    return re.sub(r"\{c(\d+)\}", lambda m: str(ws.cell(row_of(int(m.group(1))), col).value), text)

s = wb["Schemes"]
hdr_style = [copy.copy(s.cell(1, c).font) for c in range(1, 10)]
s.delete_rows(2, s.max_row)
body_font = Font(name="Arial", size=9)
rows = []
for fam, prefix, start in FAMILIES:
    if start is None:
        cols = list(range(2, 15))
        for c in cols:
            rows.append((c, c, fam, None))
    else:
        for k, c in enumerate(range(start, start + 12)):
            rows.append((c, SRC_COLS[k], fam, ws.cell(1, SRC_COLS[k]).value))
r = 2
for col, base, fam, based_on in rows:
    title, idea, good, bad = T[base]
    vals = [ws.cell(1, col).value, GROUP, fam, based_on, title, fill_names(idea, col), good, bad, ME]
    for c, v in enumerate(vals, 1):
        cell = s.cell(r, c, v)
        cell.font = body_font
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    for (b, field), note in CHECK.items():
        if b == base:
            c = {"idea": 6, "strengths": 7, "weaknesses": 8}[field]
            s.cell(r, c).fill = YELLOW
            s.cell(r, c).comment = Comment(note, "Claude")
    r += 1
s.column_dimensions["F"].width = 70
s.column_dimensions["G"].width = 40
s.column_dimensions["H"].width = 40
s.column_dimensions["I"].width = 16

# 3. cells in the group tab that look wrong: highlighted with a note, not changed
def flag(code, cols, note):
    for c in cols:
        cell = ws.cell(row_of(code), c)
        cell.fill = YELLOW
        cell.comment = Comment(note, "Claude")
EXIT = {314: "1-23 leaves through the bottom pyramid: upper 23° pyramid-exit …?",
        315: "2-13 leaves through the top pyramid: lower 23° pyramid-exit …?",
        316: "13-2 leaves through the bottom basal face: lower 23° basal-exit …?",
        317: "23-1 leaves through the top basal face: upper 23° basal-exit …?"}
for code, note in EXIT.items():
    flag(code, [8, 21, 33], "Claude: this is the exit-face scheme, but the 23° names repeat the entry-face names. " + note)
flag(312, [10, 23, 35], "Claude: 13-25 leaves through the bottom pyramid, so 'top-pyramid exit' looks swapped with 313 (23-15 leaves through the top pyramid).")
flag(313, [10, 23, 35], "Claude: 23-15 leaves through the top pyramid, so 'bottom-pyramid exit' looks swapped with 312.")
flag(316, [11], "Claude: missing space: 'pla 13-2' like the others.")

# 4. legend
h = wb["How to fill in"]
h.cell(3, 1).value = ("• One column per naming scheme, in three families: plate arcs (no tint), plates (red tint: \"plate arc\" shortened to \"plate\") "
                      "and parhelia (orange tint: \"plate arc\" replaced by \"parhelion\"). Edit any name that needs different wording.")
h.cell(h.max_row + 1, 1).value = "• Yellow cells are Claude's: in the group tab, names that look wrong; in Schemes, explanations drafted from the names. Each has a note saying what to check."
for row in h.iter_rows():
    for c in row:
        if c.value: c.font = Font(name="Arial", size=9, bold=(c.row == 1))
wb.save(OUT)
print("rows written:", r - 2)
