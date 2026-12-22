"""Rotated Parry, rotated flip Parry, rotated Hastings and rotated flip Hastings naming workbooks."""
import re, sys
sys.path.insert(0, "/home/claude/names")
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from parry_family import mir, canon
from rotated_facts import read_blocks, turn
from hierarchy_text import HIER

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
OUT = "/home/claude/names/"

ROWS = ["A1a", "A2a", "A1b", "A2b", "B1a", "B2a", "B1b", "B2b", "C1a", "C2a", "C1b", "C2b"]
blk = read_blocks()
# Parry raypaths: the descriptive block's order (the br rotation closes only with it); flip raypaths from the alphas block
PRP = {n: blk["descriptive"][i][1] for i, n in enumerate(ROWS)}
PFL = {n: blk["alphas & num"][i][3] for i, n in enumerate(ROWS)}
def has(rp): return rp[0] + "1" + rp[1:]                  # basal reflection second
DATA = {"Parry": (PRP, PFL), "Hastings": ({n: [has(r) for r in v] for n, v in PRP.items()}, {n: [has(r) for r in v] for n, v in PFL.items()})}

MOTHER_RP = {"A1": "35", "A2": "64", "B1": "53", "B2": "46", "C1": "48", "C2": "57"}
DESC = {"A1": "upper shallowcave", "A2": "lower shallowcave", "B1": "upper deepcave", "B2": "lower deepcave", "C1": "upper vex", "C2": "lower vex"}
MIRL = {"A1": "A", "A2": "B", "B1": "C", "B2": "D", "C1": "E", "C2": "F"}
ROTL = {"A1": "A", "A2": "D", "B1": "E", "B2": "B", "C1": "F", "C2": "C"}
DIR = {"a": "rb", "b": "br"}

NUM = {"a": "142°", "b": "98°"}          # rb = the mother turned 120° about the c-axis away from the light source, br = toward it
def names(W, n, flip):
    m, d = n[:2], n[2]
    f = "flip " if flip else ""
    return [f"rotated {f}{W} {n} {DIR[d]}",
            f"rotated {f}{DESC[m]} {W} {'A' if d == 'a' else 'B'} ({DIR[d]})",
            f"rotated {f}{W} {MIRL[m]}{'1' if d == 'a' else '2'} ({DIR[d]})",
            f"rotated {f}{W} {ROTL[m]}{d} ({DIR[d]})",
            f"{f}{NUM[d]} {W} {m}",
            f"{f}{NUM[d]} {DESC[m]} {W}",
            f"{f}{NUM[d]} {W} {MIRL[m]}",
            f"{f}{NUM[d]} {W} {ROTL[m]}"]
SCH = [("ABC,12,ab rb/br (alphas & num)", "Alphas & nums"),
       ("upper-lower,shallowcave-deepcave-vex,AB (descriptive)", "Descriptive"),
       ("ABCDEF,12 (successive letter MIR pairs)", "Successive letter MIR pairs"),
       ("ABCDEF,ab (raypath rotation)", "Raypath rotation"),
       ("142°-98°,ABC,12 (alphas & num)", "Alphas & nums, 142°/98°"),
       ("142°-98°,upper-lower,shallowcave-deepcave-vex (descriptive)", "Descriptive, 142°/98°"),
       ("142°-98°,ABCDEF (successive letter MIR pairs)", "Successive letter MIR pairs, 142°/98°"),
       ("142°-98°,ABCDEF (raypath rotation)", "Raypath rotation, 142°/98°"),
       ("orientation,raypath", "Orientation-raypath")]
NUMIDEA = ("Each rotated arc is its mother turned exactly 120° about the crystal's c-axis: the rb arc carries the mother's own deviation 120° further (142° = 22° + 120°), the br arc turns it 120° back (98° = 120° − 22°). "
           "The numbers replace \"rotated\" and the a/b, A/B or 1/2 labels, as for the 142° and 98° parhelia of plate crystals and the 142° and 98° tangent arcs of column crystals; the mother arcs are 22° arcs, as the parhelia and the tangent arc are. "
           "The direction can be added in parentheses as a reader option (Options tab): {n0} (rb).")
NUMFLIP = "Holds in flip: \"flip\" + the name, {flipname}. A rotated flip arc is the flipped copy of its rotated arc, so it is its flip mother turned 120° the same way, measured from the fliphelic point instead of the light source."

def chain(W, d):
    """the rotation chain of the general raypaths for one side, raw turns from A"""
    rp = DATA[W][0]
    seq = [rp[m + d][-1] for m in ("A1", "B2", "C2", "A2", "B1", "C1")]
    x, out = seq[0], [seq[0]]
    for i in range(1, 6):
        x = turn(x)
        assert canon(x) == canon(seq[i]), (W, d, x, seq[i])
        out.append(x if x == seq[i] else f"{x} (= {seq[i]})")
    assert canon(turn(x)) == canon(seq[0])
    return ", ".join(out)
for W in DATA:
    for d in "ab": chain(W, d)
    for x in "ABC":                                      # MIR partners, rotated and rotated flip
        for d in "ab":
            assert [mir(p) for p in DATA[W][0][x + "1" + d]] == DATA[W][0][x + "2" + d]
            assert sorted(canon(mir(p)) for p in DATA[W][1][x + "1" + d]) == sorted(canon(p) for p in DATA[W][1][x + "2" + d])

def T(W):
    m0 = MOTHER_RP["A1"] if W == "Parry" else has(MOTHER_RP["A1"])
    return {
     "Alphas & nums": (
      f"The mother arc's letter and number, with a for the arc rotated to the mother's red-blue side (rb) and b for the blue-red side (br): {{n0}} and {{n2}} are rotated from {W} A1 ({m0}). Each mother arc has two rotated arcs, one each way.",
      "Each rotated arc points straight to its mother, and rb or br says which way it lies.",
      f"a/b and rb/br say the same thing twice, and the letters have to be learnt as for the {W} arcs.",
      "Holds in flip: the rotated flip arcs take the same letters and directions from their flip mothers. There are no apostrophe pairs."),
     "Descriptive": (
      "The mother arc's descriptive name, with A for the rb arc and B for the br arc and the direction in parentheses: {n0}, {n2}.",
      "Ties each rotated arc to its mother in words.",
      "A and B mean nothing by themselves, and the shape and side words are the mother's: they need not describe the rotated arc.",
      "Holds in flip as an inherited name: the words name the flip mother, not the rotated flip arc's own shape or side."),
     "Successive letter MIR pairs": (
      f"The mother's MIR letter, with 1 for the rb arc and 2 for the br arc, and the direction in parentheses: {{n0}} and {{n2}} come from {W} A.",
      f"MIR partners keep successive letters: {{n0}} and {{n1}} are MIR partners, as {W} A and {W} B are.",
      "Letters and numbers that mean nothing by themselves, and the name doesn't say where the arc lies.",
      "Holds in flip: MIR partners keep successive letters."),
     "Raypath rotation": (
      f"The mother's rotation letter, with a for rb and b for br: {{n0}}. The order is real for the rotated arcs too: turning the general raypath of a rotated arc one face counterclockwise gives the general raypath of the next rotated arc on the same side. rb arcs, A to F: {chain(W, 'a')}. br arcs: {chain(W, 'b')}.",
      f"The letters keep their geometric meaning: the rotation that orders the {W} arcs also orders their rotated arcs, separately for rb and br.",
      "Letters to learn, and the name doesn't say where the arc lies.",
      "Inherited only in flip: turning a rotated flip raypath does not give the next rotated flip arc, so the rotation has no flip counterpart."),
     "Alphas & nums, 142°/98°": (
      f"The mother arc's letter and number with 142° or 98° in front: {{n0}} and {{n2}} are rotated from {W} A1 ({m0}). " + NUMIDEA,
      "Says how each rotated arc arises and where it lies relative to its mother, with one pair of numbers for the rotated arcs of plate, column and Parry crystals.",
      f"The letters have to be learnt as for the {W} arcs, and two numbers have to be kept apart.",
      NUMFLIP),
     "Descriptive, 142°/98°": (
      "The mother arc's descriptive name with 142° or 98° in front: {n0}, {n2}. " + NUMIDEA,
      "Words and numbers only, no letters: the name says which mother and which way it is turned.",
      "The shape and side words are the mother's: they need not describe the rotated arc.",
      NUMFLIP),
     "Successive letter MIR pairs, 142°/98°": (
      f"The mother's MIR letter with 142° or 98° in front: {{n0}} and {{n2}} come from {W} A, and {{n0}} and {{n1}} are MIR partners, as {W} A and {W} B are. " + NUMIDEA,
      "MIR partners keep successive letters, and the number says the direction of the turn.",
      "Letters that mean nothing by themselves.",
      NUMFLIP),
     "Raypath rotation, 142°/98°": (
      f"The mother's rotation letter with 142° or 98° in front: {{n0}}. The 142° arcs, A to F, follow each other by turning the general raypath one face counterclockwise, and so do the 98° arcs. " + NUMIDEA,
      f"The letters keep their geometric meaning within the 142° arcs and within the 98° arcs.",
      "Letters to learn.",
      "Inherited only in flip: \"flip\" + the name, {flipname}; turning a rotated flip raypath does not give the next rotated flip arc."),
     "Orientation-raypath": (
      "The orientation code and the general raypath, the one that draws the whole arc, written with \"like\": {n0}. The other raypaths draw only parts of the arc; all are listed in the Raypath column.",
      "Short and exact: the general raypath stands for the whole arc, and it is the raypath the rotation works on.",
      "A code rather than a name, and the partial raypaths are left out.",
      "Holds in flip: a rotated flip arc has one or two raypaths, and both are given ({f2})."),
    }
LEAD = ("As in the non-flip scheme, inherited from the mother flip arc, with the direction as for the rotated arcs ({c0}, {c2}). There are no apostrophe pairs: "
        "where an arc has two raypaths ({c2}: {r2}), the reflection is off an inclined face, and such arcs are not split.")
FT = {
 "Alphas & nums": ("Each rotated flip arc points straight to its flip mother, and the direction is kept.", "a/b and rb/br say the same thing twice."),
 "Descriptive": ("Ties each arc to its flip mother in words.", "The words name the flip mother; they don't describe the rotated flip arc's own shape or side."),
 "Successive letter MIR pairs": ("MIR partners keep successive letters: {c0} and {c1} are MIR partners.", "Letters and numbers to learn."),
 "Raypath rotation": ("Uses the same letters as the rotated arcs.", "The rotation does not carry over: turning {r0} one face gives {t0}, which is not a rotated flip arc."),
 "Orientation-raypath": ("Gives every raypath, so nothing is hidden: {c2}.", "Arcs with two raypaths get longer codes."),
 "Alphas & nums, 142°/98°": ("Each rotated flip arc points straight to its flip mother, and the number says which way it is turned.", "Letters to learn."),
 "Descriptive, 142°/98°": ("Words and numbers only, no letters.", "The words name the flip mother; they don't describe the rotated flip arc's own shape or side."),
 "Successive letter MIR pairs, 142°/98°": ("MIR partners keep successive letters: {c0} and {c1} are MIR partners.", "Letters to learn."),
 "Raypath rotation, 142°/98°": ("Uses the same letters as the rotated arcs.", "The rotation does not carry over: turning {r0} one face gives {t0}, which is not a rotated flip arc."),
}
PARENT_HDR = {"Alphas & nums": "ABC,12 (alphas & num)", "Descriptive": "upper-lower,shallowcave-deepcave-vex (descriptive)",
              "Successive letter MIR pairs": "ABCDEF (successive letter MIR pairs)", "Raypath rotation": "ABCDEF (raypath rotation)", "Orientation-raypath": "orientation,raypath"}
for _t in list(PARENT_HDR):
    if _t != "Orientation-raypath": PARENT_HDR[_t + ", 142°/98°"] = PARENT_HDR[_t]
NUMLEAD = ("As in the non-flip scheme: \"flip\" + the rotated arc's 142°/98° name ({c0}, {c2}). A rotated flip arc is the flipped copy of its rotated arc, so it is its flip mother turned 120° about the c-axis: "
           "the 142° arc carries the flip mother's deviation 120° further, the 98° arc turns it 120° back. There are no apostrophe pairs: where an arc has two raypaths ({c2}: {r2}), the reflection is off an inclined face, and such arcs are not split.")
CODES = {("Parry", False): 440, ("Parry", True): 452, ("Hastings", False): 464, ("Hastings", True): 476}
STATUS = "• Observation status: x = observed, p = pending confirmation, ? = uncertain, empty = not observed."

def head(ws, hs):
    for c, h in enumerate(hs, 1):
        cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP

for W in DATA:
    rps, frps = DATA[W]
    for flip in (False, True):
        tag = ("rotated flip " if flip else "rotated ") + W
        tab = tag[0].upper() + tag[1:] + " arcs"
        code0 = CODES[(W, flip)]
        hdrs = [f"{'Rotated flip' if flip else 'Rotated'} {W} - {s[0]}" for s in SCH]
        def nm(i, s):
            n = ROWS[i]
            if SCH[s][1] == "Orientation-raypath":
                return "Par " + ",".join(frps[n]) if flip else "Par like" + rps[n][-1]
            return names(W, n, flip)[s]
        wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
        ws = wb.create_sheet(tab); sc = wb.create_sheet("Schemes")
        head(ws, ["code"] + hdrs + ["Raypath", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Mother arc", "Direction"])
        for i, n in enumerate(ROWS):
            r = i + 2
            ws.cell(r, 1, code0 + i).font = N9
            for s in range(len(SCH)): ws.cell(r, 2 + s, nm(i, s)).font = N9
            mother = ("flip " if flip else "") + f"{W} {n[:2]}"
            vals = [",".join(frps[n] if flip else rps[n]), None, tab.upper(), tag + " arcs", "Parry orientation", "yes", None, mother, DIR[n[2]]]
            for k, v in enumerate(vals):
                cell = ws.cell(r, 2 + len(SCH) + k, v); cell.font = N9
                if k == 0: cell.number_format = "@"
        for k, w in enumerate([7, 22, 34, 22, 22, 18, 26, 18, 18, 18, 30, 11, 22, 9, 11, 6, 6, 16, 9]):
            ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
        ws.freeze_panes = "B2"
        if not flip:
            head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the mother arcs' scheme)", "Title shown to readers",
                      "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip", "Proposed by"])
            tt = T(W)
            f2 = "Par " + ",".join(frps["A1b"])
            for s, (h, title) in enumerate(SCH):
                flipname = names(W, ROWS[0], True)[s] if s < 8 else ""
                sub = lambda t: re.sub(r"\{n(\d+)\}", lambda m: nm(int(m.group(1)), s), t).replace("{f2}", f2).replace("{flipname}", flipname)
                vals = [hdrs[s], tab, f"{W} arcs", f"{W} - {PARENT_HDR[title]}", title] + [sub(x) for x in tt[title]] + [ME]
                for k, v in enumerate(vals, 1):
                    cell = sc.cell(s + 2, k, v); cell.font = N9; cell.alignment = WRAP
            widths = (36, 18, 13, 10, 22, 70, 40, 40, 45, 16)
        else:
            head(sc, ["Column header (exactly as in the group tab)", "Group", "Term", "Based on (the rotated scheme it parallels)",
                      "Title shown to readers", "Idea in a sentence or two", "Strengths in flip", "Weaknesses in flip", "Proposed by"])
            for s, (h, title) in enumerate(SCH):
                def sub(t):
                    t = t.replace("{t0}", turn(frps[ROWS[0]][0]))
                    t = re.sub(r"\{r(\d+)\}", lambda m: ",".join(frps[ROWS[int(m.group(1))]]), t)
                    return re.sub(r"\{c(\d+)\}", lambda m: nm(int(m.group(1)), s), t)
                idea = (("The orientation code and the raypath; where a rotated flip arc has two raypaths, both are given ({c0}; {c2}). "
                         "No apostrophes are needed: the arcs are not split.") if title == "Orientation-raypath" else NUMLEAD if "142°" in title else LEAD) + (" The basal reflection is written second." if W == "Hastings" else "")
                good, bad = FT[title]
                based = f"Rotated {W} - {SCH[s][0]}"
                vals = [hdrs[s], tab, f"{W} arcs", based, title, sub(idea), sub(good), sub(bad), ME]
                for k, v in enumerate(vals, 1):
                    cell = sc.cell(s + 2, k, v); cell.font = N9; cell.alignment = WRAP
            widths = (40, 22, 13, 36, 22, 70, 45, 50, 16)
        for col, w in zip("ABCDEFGHIJ", widths): sc.column_dimensions[col].width = w
        lines = ["How this workbook is laid out",
                 f"• One row per {tag} arc, codes {code0}–{code0 + 11} (placeholders). Each mother arc has two rotated arcs, one on each side: rb (the mother arc's red-blue direction) and br (blue-red). \"Mother arc\" names the mother in the Alphas & nums scheme.",
                 "• The Raypath column gives every raypath in full, comma-separated." + ("" if flip else " The last one is the general raypath, which draws the whole arc; the others draw only parts of it. Orientation-raypath uses the general one, written \"like\" + raypath."),
                 "• rb/br is part of the Alphas & nums names and is added in parentheses in the other a/b schemes.",
                 "• The four 142°/98° schemes name the same arcs by how they arise: each rotated arc is its mother turned exactly 120° about the crystal's c-axis, the rb arc carrying the mother's own deviation 120° further (142° = 22° + 120°), the br arc turning it 120° back (98° = 120° − 22°). For the Parry arcs that is away from the light source and toward it. "
                 "Checked by ray tracing for all six Parry and six Hastings mothers. The numbers match the 142° and 98° parhelia (plate crystals) and the 142° and 98° tangent arcs (column crystals). "
                 "The direction (the Direction column) can be added in parentheses as a reader option (Options tab).",
                 *HIER, STATUS, "• The Raypath column is formatted as text."]
        if flip: lines.insert(3, "• No apostrophe pairs: where a rotated flip arc has two raypaths, the reflection is off an inclined face, and such arcs are not split. Orientation-raypath gives both raypaths.")
        if W == "Hastings": lines.insert(3, "• Hastings raypaths are the rotated Parry raypaths with the reflection off basal face 1 written second (3647 → 31647).")
        for r, t in enumerate(lines, 1): lg.cell(r, 1, t).font = B9 if r == 1 else N9
        lg.column_dimensions["A"].width = 140
        op = wb.create_sheet("Options")
        head(op, ["Choice", "Applies to", "Option", "Idea", "Strengths", "Weaknesses", "Proposed by"])
        ex = names(W, ROWS[0], flip)[4]
        opts = [("Direction label", "the 142°/98° schemes", "none", f"The name alone: {ex}.", "Short.", "The direction is read from the number only."),
                ("Direction label", "the 142°/98° schemes", "(rb) / (br)", f"The direction from the Direction column in parentheses: {ex} (rb).",
                 "Says at a glance on which side of the mother the arc lies along the solar vertical.", "Longer, and says the direction twice.")]
        for r, o in enumerate(opts, 2):
            for k, v in enumerate(list(o) + [ME], 1):
                cell = op.cell(r, k, v); cell.font = N9; cell.alignment = WRAP
        for col, w in zip("ABCDEFG", (16, 20, 12, 50, 40, 36, 16)): op.column_dimensions[col].width = w
        wb.save(OUT + f"halo_names_{tag.replace(' ', '_').lower()}_arcs.xlsx")
print("built")
