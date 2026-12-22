"""Parry and Hastings arcs and their flip arcs. Parry orientation: c-axis horizontal, prism faces 3 (top) and 6 (bottom) horizontal,
4 and 8 the upper inclined faces, 5 and 7 the lower ones; basal faces 1 and 2 vertical. Raypaths written without dashes.
A Hastings raypath is the Parry raypath with an internal reflection off basal face 1 (Marko's convention); in flip arcs it comes second."""
EQUIV = [str.maketrans("4857", "8475"), str.maketrans("12", "21"), str.maketrans("485712", "847521")]   # the oriented crystal's symmetries
MIRT = str.maketrans("364587", "635478")           # MIR, top-bottom
UPPER = set("48")

def basal_second(rp):
    """the basal and horizontal-face reflections commute (same exit direction), so write the basal one second, as in the names"""
    if len(rp) == 4 and rp[2] in "12" and rp[1] in "36": return rp[0] + rp[2] + rp[1] + rp[3]
    return rp
def canon(rp):
    rp = basal_second(rp)
    return min([rp] + [rp.translate(t) for t in EQUIV])
def mir(rp): return rp.translate(MIRT)
def rev(rp): return rp[::-1]

PARRY = ["35", "64", "53", "46", "48", "57"]       # A1 A2 B1 B2 C1 C2 in Marko's sheet

def parry_flips(p):
    a, b = p[0], p[1]
    if a in "36": return [("", a + ("6" if a == "3" else "3") + mir(b))]
    if b in "36": return [("", p + ("6" if b == "3" else "3"))]
    other, same = ("6", "3") if a in UPPER else ("3", "6")       # ' = horizontal face on the other side from the parent's inclined faces
    return [("'", a + other + mir(b)), ("''", a + same + mir(b))]

def hastings(rp): return rp[0] + "1" + rp[1:]      # basal reflection second: 35 -> 315, 364 -> 3164

def group(kind):
    t = hastings if kind == "Hastings" else (lambda r: r)
    parents = [t(p) for p in PARRY]
    flips = []                                     # (parent index, apostrophe, raypath)
    for i, p in enumerate(PARRY):
        for ap, rp in parry_flips(p):
            flips.append((i, ap, t(rp)))
    return parents, flips

def check(kind):
    parents, flips = group(kind)
    P = {canon(r): i for i, r in enumerate(parents)}
    F = {canon(r): k for k, (_, _, r) in enumerate(flips)}
    assert len(P) == 6 and len(F) == 8
    # the relations the texts rely on, identical for Parry and Hastings
    assert P[canon(mir(parents[0]))] == 1 and P[canon(rev(parents[0]))] == 2           # MIR(A1) = A2, reverse(A1) = B1
    assert F[canon(mir(flips[4][2]))] == 6 and F[canon(rev(flips[4][2]))] == 7          # MIR keeps the apostrophe, reverse swaps it
    assert F[canon(rev(flips[0][2]))] == 3 and F[canon(mir(flips[0][2]))] == 1          # reverse of flip A1 = flip B2; MIR = flip A2
    return parents, flips

if __name__ == "__main__":
    for k in ("Parry", "Hastings"):
        print(k, check(k))
