from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
B, Nf = Font(name="Arial", size=9, bold=True), Font(name="Arial", size=9)
W = Alignment(wrap_text=True, vertical="top")
SEC = PatternFill("solid", fgColor="E8E8E8")
rows = [
 ("REAR: two mirrors at right angles, a basal and a prism face (like 3_); the light turns half-way round their common edge",),
 ("315673", "A", "35673 + 316", "rear diffuse arc A (Greenler arc)", "flip parhelic circle; flip Liljequist parhelia (regular hexagons)", "rear diffuse halo A"),
 ("3157", "B", "357 + 316", "rear diffuse arc B (Tränkle arc)", "flip parhelic circle", "rear diffuse halo B"),
 ("3145", "C", "345 + 316", "rear diffuse arc C", "flip parhelic circle", "rear diffuse halo C"),
 ("1231", "D", "132 + 121", "rear diffuse arc D", "flip parhelic circle", "rear diffuse halo D"),
 ("3163", "E", "363 + 316", "rear diffuse arc E", "flip parhelic circle", "rear diffuse halo E"),
 ("3_", "plain", "3 + 1", "plain rear diffuse arc", "flip parhelic circle", "plain rear diffuse halo"),
 ("FRONT: a single prism mirror (like 3)",),
 ("35673", "A", "half of 315673", "front diffuse arc A", "parhelic circle; Liljequist parhelia (regular hexagons)", "front diffuse halo A"),
 ("357", "B", "half of 3157", "front diffuse arc B (87° arc)", "parhelic circle", "front diffuse halo B (87° cloud)"),
 ("345", "C", "half of 3145", "front diffuse arc C", "parhelic circle", "front diffuse halo C"),
 ("132", "D", "half of 1231", "front diffuse arc D (116° arc)", "parhelic circle", "front diffuse halo D (with 316; 116° cloud)"),
 ("363", "E", "half of 3163", "front diffuse arc E", "parhelic circle", "front diffuse halo E (with 121)"),
 ("3", "plain", "half of 3_", "plain front diffuse arc", "parhelic circle", "plain front diffuse halo (with 1)"),
 ("A SINGLE BASAL MIRROR (like 1): front in random orientation; no diffuse arcs in column orientation",),
 ("316", "", "half of 315673, 3157, 3145, 3163", "column parhelic circle", "fliphelion (subsun)", "front diffuse halo D (with 132)"),
 ("121", "", "half of 1231", "column parhelic circle", "fliphelion (subsun)", "front diffuse halo E (with 363)"),
 ("1", "plain", "half of 3_", "column parhelic circle", "fliphelion (subsun)", "plain front diffuse halo (with 3)"),
 ("SPOTS: where a family's arcs cross; no letter, since the arc can't be told",),
 ("rear", "", "", "rear diffuse arc anthelion; rear diffuse arc flipanthelion", "", "rear diffuse halo flipanthelion"),
 ("front", "", "", "front diffuse arc fliphelion (the like 3 spot)", "", "none: the front halos centre on the light source itself"),
]
wb = Workbook(); ws = wb.active; ws.title = "Sorted"
heads = ["Raypath", "Letter", "Halves (rear) / half of (front)", "Column orientation", "Plate orientation", "Random orientation"]
for c, h in enumerate(heads, 1):
    x = ws.cell(1, c, h); x.font = B; x.alignment = W
r = 2
for row in rows:
    if len(row) == 1:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
        x = ws.cell(r, 1, row[0]); x.font = B; x.fill = SEC; x.alignment = W
    else:
        for c, v in enumerate(row, 1):
            x = ws.cell(r, c, v); x.font = Nf; x.alignment = W
            if c == 1: x.number_format = "@"
    r += 1
notes = ["Notes",
 "• Each corner raypath is its prism-mirror half and its basal-mirror half put together: 1231 = 132 + 121, 3163 = 363 + 316. The prism entries (315673, 3157, 3145, 3163) all share 316 as their basal half; the basal entry 1231 has 121.",
 "• The earlier table took 132 as D's front member (prism half) but 316 as E's random member (basal half), mixing the two kinds; 121 had no place. Here every front A–E is the prism half, and the basal halves have their own section.",
 "• Column orientation: the basal mirror stands vertical (its normal is the c-axis, horizontal), so 316, 121 and 1 make the column parhelic circle, not diffuse arcs. Plate orientation: prism mirrors stand vertical (parhelic circle), the basal mirror lies horizontal (fliphelion, i.e. subsun), and the corners turn the light about a horizontal axis (flip parhelic circle, at the light elevation below the horizon).",
 "• Random orientation: everything is symmetric about the line from the light source to the antisolar point; rear halos centre on the antisolar (flipanthelic) point, front halos on the light source. Raypaths of the same shape look alike there whichever face plays which part, so the basal-mirror raypaths join the prism-mirror ones: 132 and 316 (in, off a face at right angles, out through the face parallel to the entry) make front diffuse halo D; 363 and 121 (off the face parallel to the entry, out where they came in) make front diffuse halo E; 3 and 1 the plain front diffuse halo.",
 "• 131 and 313 are not kaleidoscopic: refraction does not cancel in them."]
r += 1
for t in notes:
    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=6)
    x = ws.cell(r, 1, t); x.font = B if t == "Notes" else Nf; x.alignment = W
    ws.row_dimensions[r].height = 12 if t == "Notes" else 30
    r += 1
for col, w in zip("ABCDEF", (9, 7, 26, 40, 42, 44)): ws.column_dimensions[col].width = w
ws.freeze_panes = "A2"
wb.save("diffuse_raypaths_sorted.xlsx"); print("ok")
