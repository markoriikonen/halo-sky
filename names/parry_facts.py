"""Parry and flip Parry arcs. Parry orientation: c-axis horizontal, prism faces 3 (top) and 6 (bottom) horizontal,
4 and 8 the upper inclined faces, 5 and 7 the lower ones. Raypaths written without dashes, as in Marko's tables."""
EQUIV = str.maketrans("4857", "8475")        # the crystal's symmetry: 4<->8, 5<->7
MIRT = str.maketrans("364587", "635478")     # MIR, top-bottom: 3<->6, 4<->5, 8<->7
UPPER, LOWER = set("48"), set("57")

def canon(rp): return min(rp, rp.translate(EQUIV))
def mir(rp): return rp.translate(MIRT)
def rev(rp): return rp[::-1]

PARENTS = {400: "35", 401: "64", 402: "53", 403: "46", 404: "48", 405: "57"}
LOGCODE = {400: "USP", 401: "LSP", 402: "UDP", 403: "LDP", 404: "UVP", 405: "LVP"}
OBS = {400: "x", 401: "p", 402: "p", 403: "x", 404: "x", 405: "x"}   # ✔️ = x; ⚪ = p, pending confirmation (seen in Marko's Rovaniemi photos, awaiting the community's nod)

def flips(code):
    """Insert a reflection off a horizontal face; the exit face moves to its mirror on the other side.
    Arcs whose raypath already uses a horizontal face (shallowcave, deepcave) get one flip arc, no apostrophe.
    Vex arcs: ' = reflection off the horizontal face on the other side from the parent's inclined faces, '' = same side."""
    p = PARENTS[code]; a, b = p[0], p[1]
    if a in "36":                                    # 35 -> 364, 64 -> 635
        return [("", a + ("6" if a == "3" else "3") + mir(b))]
    if b in "36":                                    # 53 -> 536, 46 -> 463
        return [("", p + ("6" if b == "3" else "3"))]
    side = "t" if a in UPPER else "b"
    other, same = ("6", "3") if side == "t" else ("3", "6")
    return [("'", a + other + mir(b)), ("''", a + same + mir(b))]

ROWS = []
c = 420
for p in PARENTS:
    for ap, rp in flips(p):
        ROWS.append((c, p, ap, rp)); c += 1
BY = {canon(r[3]): r[0] for r in ROWS}

if __name__ == "__main__":
    for r in ROWS: print(r)
    for code, p, ap, rp in ROWS:
        print(code, rp, "MIR ->", BY.get(canon(mir(rp))), "reverse ->", BY.get(canon(rev(rp))))
    PB = {canon(v): k for k, v in PARENTS.items()}
    for k, v in PARENTS.items():
        print("parent", k, v, "MIR ->", PB.get(canon(mir(v))), "reverse ->", PB.get(canon(rev(v))))
