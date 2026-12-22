"""Kaleidoscopic quartets for the Parry face-4 (60°), pyramid 13 (28°) and pyramid 14 (64°) mirrors.
Raypath analogy: anthelic = C M R_m (fliphelic + end-face reflection).  Sky analogy: anthelic = Rot_z(180) R_perp,
R_perp = mirror at right angles to the helic mirror, sharing its horizontal line. Flip = M times the arc's map."""
import sys, itertools, math
sys.path.insert(0, "/home/claude/names")
import numpy as np
from oddparry_facts import N, FACES, fmt, hrange, canon
def R(v): v = np.asarray(v, float); v = v / np.linalg.norm(v); return np.eye(3) - 2 * np.outer(v, v)
Mz, Ly, Cx, Rz = np.diag([1.0, 1, -1]), np.diag([1.0, -1, 1]), np.diag([-1.0, 1, 1]), np.diag([-1.0, -1, 1])
SYM = [np.eye(3), Ly, Cx, Ly @ Cx]
def perp(n):
    l = np.cross(n, [0, 0, 1.0]); l /= np.linalg.norm(l)        # horizontal line of the mirror
    return np.cross(n, l)
T = {}
for f, tilt in ((4, 60), (13, 28), (14, 64)):
    n = N(f); Rm = R(n)
    maps = {"helic": Rm, "fliphelic": Mz @ Rm,
            "anthelic (raypath analogy)": Cx @ Mz @ Rm, "flipanthelic (raypath analogy)": Cx @ Rm,
            "anthelic (sky analogy)": Rz @ R(perp(n)), "flipanthelic (sky analogy)": Mz @ Rz @ R(perp(n))}
    for nm, A in maps.items():
        for S in SYM: T.setdefault(tuple(np.round(S @ A @ S, 6).ravel() + 0.0), []).append(f"{tilt}° {nm}")
NK = {tuple(np.round(N(f), 6) + 0.0): f for f in FACES}
RF = {f: R(N(f)) for f in FACES}
found = {}
for k in (1, 2, 3, 4):
    for seq in itertools.product(FACES, repeat=k):
        if any(a == b for a, b in zip(seq, seq[1:])): continue
        G = np.eye(3)
        for f in seq: G = RF[f] @ G
        names = T.get(tuple(np.round(G, 6).ravel() + 0.0))
        if not names: continue
        for e in FACES:
            if e == seq[0]: continue
            x = NK.get(tuple(np.round(-G @ N(e), 6) + 0.0))
            if x and x != seq[-1]:
                for nm in names: found.setdefault(nm, set()).add(canon((e, *seq, x)))
import json
out = {}
for tilt in (60, 28, 64):
    for nm in ("helic", "fliphelic", "anthelic (raypath analogy)", "flipanthelic (raypath analogy)", "anthelic (sky analogy)", "flipanthelic (sky analogy)"):
        key = f"{tilt}° {nm}"
        rps = sorted(found.get(key, []), key=lambda r: (len(r), r))
        work = []
        for r in rps:
            if len(work) >= 8: break
            g = hrange(r, 3)
            if g: work.append((fmt(r), g))
        out[key] = {"n": len(rps), "work": work}
        print(f"{key:36} {len(rps):4} paths; working: {work}")
json.dump(out, open("helic_quartet2.json", "w"))
