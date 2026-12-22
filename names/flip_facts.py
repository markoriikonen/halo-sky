"""Flip odd radius plate arcs derived from our (authoritative) non-flip table.
Faces: 1, 2 basal (top, bottom); 3..8 prism at azimuth (k-3)*60; 13..18 top pyramid, 23..28 bottom pyramid above/below prism k.
"""
from itertools import product

def parse(f):
    f = int(f)
    if f in (1, 2): return ("B", "t" if f == 1 else "b", None)
    if 3 <= f <= 8: return ("P", None, (f - 3) * 60)
    tier = "t" if f // 10 == 1 else "b"
    return ("Y", tier, (f % 10 - 3) * 60)

def unparse(t):
    kind, tier, az = t
    if kind == "B": return "1" if tier == "t" else "2"
    k = az // 60 + 3
    if kind == "P": return str(k)
    return ("1" if tier == "t" else "2") + str(k)

def path(s): return [parse(x) for x in s.split("-")]
def show(p): return "-".join(unparse(t) for t in p)

def transforms(p):
    out = []
    for s, r in product((1, -1), range(0, 360, 60)):
        q = [(k, tier, None if az is None else (s * az + r) % 360) for k, tier, az in p]
        out.append(show(q))
    return out

def canon(s): return min(transforms(path(s)), key=lambda x: (len(x), x))
def mir(s): return show([(k, {"t": "b", "b": "t", None: None}[tier], az) for k, tier, az in path(s)])
def rev(s): return "-".join(reversed(s.split("-")))
def swap_tier(t): return (t[0], {"t": "b", "b": "t", None: None}[t[1]], t[2])

PARENTS = {300: "13-6", 301: "23-6", 302: "3-16", 303: "3-26", 304: "13-5", 305: "23-5", 306: "3-15", 307: "3-25",
           308: "13-16", 309: "23-26", 310: "13-15", 311: "23-25", 312: "13-25", 313: "23-15",
           314: "1-23", 315: "2-13", 316: "13-2", 317: "23-1"}
FLIP23 = {314: "1-2-13", 315: "2-1-23", 316: "13-2-1", 317: "23-1-2"}

def flips(code):
    """[(apostrophe, raypath)]: a reflection off a basal face inserted, the pyramid exit moving to the other tier.
    ' = reflection off the basal face on the other side from the parent's pyramid face, '' = the same side (Marko, 4 Dec 2026)."""
    if code in FLIP23: return [("", FLIP23[code])]
    a, b = path(PARENTS[code])
    pyr_tier = a[1] if a[0] == "Y" else b[1]
    other = "2" if pyr_tier == "t" else "1"
    same = "1" if pyr_tier == "t" else "2"
    exit_ = swap_tier(b) if b[0] == "Y" else b
    return [(ap, f"{unparse(a)}-{R}-{unparse(exit_)}") for ap, R in (("'", other), ("''", same))]

ROWS = []          # (flip code, parent code, apostrophe, raypath)
c = 320
for p in PARENTS:
    for ap, rp in flips(p):
        ROWS.append((c, p, ap, rp)); c += 1
BY_CANON = {canon(rp): code for code, _, _, rp in ROWS}

if __name__ == "__main__":
    for r in ROWS: print(r)
    # MIR partner and reverse of each flip arc, as flip codes
    for code, p, ap, rp in ROWS:
        m = BY_CANON.get(canon(mir(rp))); v = BY_CANON.get(canon(rev(rp)))
        print(code, rp, "MIR ->", m, "reverse ->", v)
    # the same for the parents, to compare
    PC = {canon(v): k for k, v in PARENTS.items()}
    for k, v in PARENTS.items():
        print("parent", k, v, "MIR ->", PC.get(canon(mir(v))), "reverse ->", PC.get(canon(rev(v))))
