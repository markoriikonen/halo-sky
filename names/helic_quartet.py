import sys, itertools
sys.path.insert(0, "/home/claude/names")
import numpy as np
from oddparry_facts import N, FACES, fmt, hrange, canon
def R(f): v = N(f); return np.eye(3) - 2 * np.outer(v, v)
Mz, Ly, Cx = np.diag([1.0, 1, -1]), np.diag([1.0, -1, 1]), np.diag([-1.0, 1, 1])
SYM = [np.eye(3), Ly, Cx, Ly @ Cx]
key = lambda A: tuple(np.round(A, 6).ravel() + 0.0)
T = {}
for m, tilt in ((4, 60), (13, 28), (14, 64)):
    for nm, A in (("helic", R(m)), ("fliphelic", Mz @ R(m)), ("anthelic", Cx @ R(m)), ("flipanthelic", Mz @ Cx @ R(m))):
        for S in SYM: T[key(S @ A @ S)] = f"{tilt}° {nm}"
found = {}
for k in (1, 2, 3):
    for seq in itertools.product(FACES, repeat=k):
        if any(a == b for a, b in zip(seq, seq[1:])): continue
        G = np.eye(3)
        for f in seq: G = R(f) @ G
        name = T.get(key(G))
        if not name: continue
        for e in FACES:
            if e == seq[0]: continue
            w = -G @ N(e)
            for x in FACES:
                if x != seq[-1] and np.allclose(N(x), w): found.setdefault(name, set()).add(canon((e, *seq, x)))
for tilt in (60, 28, 64):
    for nm in ("helic", "fliphelic", "anthelic", "flipanthelic"):
        rps = sorted(found.get(f"{tilt}° {nm}", []), key=lambda r: (len(r), r))
        ok = [(fmt(r), hrange(r, 3)) for r in rps if len(r) <= (5 if "flipanthelic" in nm else 4)]
        ok = [o for o in ok if o[1]][:6]
        print(f"{tilt}° {nm:12}", len(rps), "paths; shortest working:", ok)
