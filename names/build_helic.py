"""Helic arcs group, first part: the pyramid (odd radius) helic arcs and their fliphelic arcs.
Plate orientation: 62° (pyramid faces). Parry orientation: 28° (pyramid face 13) and 64° (pyramid face 14)."""
import sys
sys.path.insert(0, "/home/claude/names")
import numpy as np
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from hierarchy_text import STATUS, HIER
import oddparry_facts as PA          # Parry frame: x = c-axis, z up
import plate_helic as PL             # plate frame: z = c-axis, up

ME = "Marko Riikonen"
B9, N9 = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
WRAP = Alignment(wrap_text=True, vertical="top")
OUT = "/home/claude/names/"
def Rm(v): v = np.asarray(v, float); v = v / np.linalg.norm(v); return np.eye(3) - 2 * np.outer(v, v)
Mz = np.diag([1.0, 1, -1])

# (tilt, orientation, mirror faces, flip?, raypaths)
ARCS = [
 (62, "pla", (13, 23), False, ["13", "23", "13-26-13", "23-16-23"]),
 (62, "pla", (13, 23), True,  ["13-2-16-23", "13-26-1-23", "13-1-16-23", "13-26-2-23", "23-1-26-13", "23-16-2-13", "23-2-26-13", "23-16-1-13"]),
 (28, "Par", (13, 16), False, ["13", "16", "13-26-13", "16-23-16"]),
 (64, "Par", (14, 15), False, ["14", "15", "14-27-14", "15-28-15"]),
 (28, "Par", (13, 16), True,  ["13-6-23-16", "13-26-3-16", "16-3-26-13", "16-23-6-13"]),
 (64, "Par", (14, 15), True,  ["14-6-28-15", "14-27-6-15", "14-27-3-15", "14-3-28-15", "15-3-27-14", "15-6-27-14", "15-28-3-14", "15-28-6-14"]),
]
# ---- checks: every raypath is kaleidoscopic (refraction cancels) with the helic or fliphelic map of its mirror, and lets light through
SYM_PA = [np.eye(3), np.diag([1.0, -1, 1]), np.diag([-1.0, 1, 1]), np.diag([-1.0, -1, 1])]
RANGES = {}
def ext_range(mod, f):
    """external reflection: light elevations at which the light can strike the face from outside"""
    ok = [h for h in range(-90, 91, 3) if any(
        np.array([np.cos(np.radians(h)) * np.cos(p), np.cos(np.radians(h)) * np.sin(p), np.sin(np.radians(h))]) @ mod.N(f) > 1e-9
        for p in np.linspace(0, 2 * np.pi, 240, endpoint=False))]
    return (min(ok), max(ok))
for tilt, o, faces, flip, rps in ARCS:
    mod = PL if o == "pla" else PA
    syms = PL.SYM if o == "pla" else SYM_PA
    n0 = mod.N(faces[0])
    assert abs(90 - np.degrees(np.arcsin(abs(n0[2]))) - tilt) < 0.6, (tilt, o)            # face plane tilt
    target = (Mz @ Rm(n0)) if flip else Rm(n0)
    rr = []
    for s in rps:
        rp = tuple(int(f) for f in s.split("-"))
        if len(rp) == 1:
            G = Rm(mod.N(rp[0])); g = ext_range(mod, rp[0])
        else:
            G = np.eye(3)
            for f in rp[1:-1]: G = Rm(mod.N(f)) @ G
            assert np.allclose(G @ mod.N(rp[0]), -mod.N(rp[-1])), s
            g = mod.hrange(rp, 3)
        assert any(np.allclose(G, S @ target @ S.T) for S in syms), s
        assert g, s
        rr.append(f"{s} ({g[0]:+d}…{g[1]:+d})")
    RANGES[(tilt, flip)] = "; ".join(rr)

SIZE = {62: None, 28: "small", 64: "large"}
def names(tilt, o, faces, flip):
    kind = "fliphelic" if flip else "helic"
    crystal = "plate pyramid" if o == "pla" else f"{SIZE[tilt]} Parry pyramid"
    like = f"{o} like{faces[0]},{faces[1]}"
    return [f"{tilt}° {kind} arc", f"{crystal} {kind} arc", ("flip " if flip else "") + like]
SCHEMES = ["Mirror tilt", "Crystal & size", "Orientation-raypath"]
HDR = ["Helic - mirror tilt", "Helic - crystal,size", "Helic - orientation,raypath"]
TEXT = {
 "Mirror tilt": ("The tilt of the reflecting face from the horizontal, as in the common helic arc's 60°: 62° helic arc (plate pyramid faces), 28° and 64° helic arcs (Parry pyramid faces 13 and 14). Each loop reaches twice the tilt from the light source along the solar vertical: 124°, 56° and 128°. "
                 "The common helic arc keeps the bare name, as the 22° parhelion is just the parhelion; where the numbered ones stand beside it, it can be written (60°) helic arc.",
                 "Short and exact, and true whichever crystals make the arc: the number describes the loop, not its cause. Any further helic arc gets its own number without touching the others.",
                 "A number to learn for each arc, which a newcomer may take for a radius. 60° is never said of the common helic arc, so the scheme rests on the parhelion precedent.",
                 "Fliphelic arcs take their mirror's number: 28° fliphelic arc. The common fliphelic, anthelic (Tricker) and flipanthelic arcs stay unnumbered."),
 "Crystal & size": ("The crystal that makes the arc: plate pyramid helic arc (62°), and small and large Parry pyramid helic arcs (28° and 64°), told apart by the size of their loops. The common helic arc, from Parry prism faces, keeps the bare name.",
                 "Says where the arc comes from, with no numbers; \"pyramid helic arc\" has a history of use.",
                 "Long, and the name is an attribution: it would be wrong if another crystal turned out to make the arc. \"Large\" only contrasts with the small one: the 64° loop is barely larger than the common helic arc's.",
                 "Fliphelic arcs likewise: plate pyramid fliphelic arc, small Parry pyramid fliphelic arc."),
 "Orientation-raypath": ("The orientation code and \"like\" with the reflecting faces of the MIR pair, one for light from above and one from below: pla like13,23 (62°), Par like13,16 (28°), Par like14,15 (64°). "
                 "Each helic arc is above all an external reflection off that face, the main raypath in practice; the same direction also comes through the crystal: in through the face, a reflection off the parallel face across the crystal, and out again (13-26-13).",
                 "Names the mirror exactly, and the faces give the tilt.",
                 "A code rather than a name, and like13 must not be read as raypath 1-3 (the circumzenithal arc in plate orientation). The context of the group rules that out.",
                 "A fliphelic arc has no external-reflection form, so it is named with flip: flip Par like13,16. Its raypaths, up to eight, are in the Raypath column."),
}

wb = Workbook(); lg = wb.active; lg.title = "How to fill in"
ws = wb.create_sheet("Helic arcs"); sc = wb.create_sheet("Schemes")
heads = ["code"] + HDR + ["Raypath", "Raypath light elevation ranges (trace)", "Observation status", "Group", "Family", "Orientation class", "Rare", "Mark", "Log code"]
for c, h in enumerate(heads, 1):
    cell = ws.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for k, (tilt, o, faces, flip, rps) in enumerate(ARCS):
    row = [770 + k] + names(tilt, o, faces, flip)
    crystal = "plate pyramid" if o == "pla" else "Parry pyramid"
    row += [",".join(rps), RANGES[(tilt, flip)],
            "x" if (tilt in (62, 64) and not flip) else None, "HELIC ARCS", f"{crystal} {'fliphelic' if flip else 'helic'} arcs",
            ("Plate" if o == "pla" else "Parry") + " orientation, pyramid crystals", "yes", "O", "OHA" if (tilt == 62 and not flip) else None]
    for j, v in enumerate(row):
        cell = ws.cell(k + 2, j + 1, v); cell.font = N9
        if heads[j] in ("Raypath", "Raypath light elevation ranges (trace)"): cell.number_format = "@"; cell.alignment = WRAP
for k, w in enumerate([7, 20, 32, 22, 44, 66, 11, 13, 28, 30, 6, 6, 8]):
    ws.column_dimensions[ws.cell(1, k + 1).column_letter].width = w
ws.freeze_panes = "B2"
for c, h in enumerate(["Column header (exactly as in the group tab)", "Group", "Term", "Based on", "Title shown to readers", "Idea in a sentence or two", "Strengths", "Weaknesses", "In flip (fliphelic arcs)", "Proposed by"], 1):
    cell = sc.cell(1, c, h); cell.font = B9; cell.alignment = WRAP
for s, nm in enumerate(SCHEMES):
    for j, v in enumerate([HDR[s], "Helic arcs", None, None, nm, *TEXT[nm], ME], 1):
        cell = sc.cell(s + 2, j, v); cell.font = N9; cell.alignment = WRAP
for col, w in zip("ABCDEFGHIJ", (30, 12, 8, 8, 20, 70, 42, 45, 40, 16)): sc.column_dimensions[col].width = w
lines = ["How this workbook is laid out",
 "• Group: Helic arcs, the mirror arcs of all orientations, named under one scheme. This first part holds the pyramid (odd radius) helic arcs and their fliphelic arcs, codes 770–775 (placeholders). The common helic arc with its fliphelic, anthelic (Tricker) and flipanthelic arcs, and Bottlinger's rings, are to come.",
 "• Families stay within one orientation: plate pyramid helic arcs, plate pyramid fliphelic arcs, Parry pyramid helic arcs (28°, 64°), Parry pyramid fliphelic arcs (28°, 64°). A family with a single halo gets no heading of its own on the site.",
 "• A helic arc's main raypaths are the external reflections off the mirror faces (13 and 23, or 13 and 16, or 14 and 15: one for light from above, one from below), listed first; simulations of real displays draw the helic arcs from these. "
 "The internal raypaths after them give the same directions exactly: entry and exit refraction cancel, so the reflections alone set the direction (in and out through the mirror face, with a reflection off the parallel face across the crystal: 13-26-13). "
 "A fliphelic arc adds a reflection off a horizontal face (basal 1 or 2 in plate orientation, prism 3 or 6 in Parry orientation); the second half of each fliphelic list serves light from below.",
 "• Light elevation ranges by Claude from a direction-only trace (n = 1.31, pyramid faces at 62° to the basal plane). Whether a real crystal's shape shades a raypath is not included: that is for Lumice.",
 "• Observation status: the 62° helic arc (display log OHA, \"odd radius helic arc\") and the 64° helic arc are observed.",
 *HIER, STATUS, "• The raypath columns are formatted as text."]
for rr, t in enumerate(lines, 1): lg.cell(rr, 1, t).font = B9 if rr == 1 else N9
lg.column_dimensions["A"].width = 140
wb.save(OUT + "halo_names_helic_arcs.xlsx")
for k, a in enumerate(ARCS): print(770 + k, names(*a[:4]), "|", RANGES[(a[0], a[3])][:70])
