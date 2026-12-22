"""Kaleidoscopic raypaths in Parry-oriented pyramidal crystals: output = G * input exactly when G n_entry = -n_exit."""
import sys, itertools, math
sys.path.insert(0, "/home/claude/names")
import numpy as np
from oddparry_facts import N, FACES, fmt, trace, sky, hrange, canon, mir
def R(f): v = N(f); return np.eye(3) - 2 * np.outer(v, v)
Mz = np.diag([1.0, 1, -1]); Ly = np.diag([1.0, -1, 1]); Cx = np.diag([-1.0, 1, 1])
SYM = [np.eye(3), Ly, Cx, Ly @ Cx]
TARGETS = {"60° helic (R4)": R(4), "60° fliphelic (M R4)": Mz @ R(4),
           "28° helic (R13)": R(13), "28° fliphelic (M R13)": Mz @ R(13),
           "64° helic (R14)": R(14), "64° fliphelic (M R14)": Mz @ R(14)}
def match(G):
    for name, A in TARGETS.items():
        if any(np.allclose(G, S @ A @ S) for S in SYM): return name
    return None
normals = {f: N(f) for f in FACES}
found = {}
for k in (1, 2, 3):
    for seq in itertools.product(FACES, repeat=k):
        if any(a == b for a, b in zip(seq, seq[1:])): continue
        G = np.eye(3)
        for f in seq: G = R(f) @ G
        name = match(G)
        if not name: continue
        for e in FACES:
            if e == seq[0]: continue
            want = -G @ normals[e]
            for x in FACES:
                if x != seq[-1] and np.allclose(normals[x], want):
                    rp = (e, *seq, x)
                    found.setdefault(name, set()).add(canon(rp))
for name in TARGETS:
    print("==", name)
    for rp in sorted(found.get(name, []), key=lambda r: (len(r), r)):
        rg = hrange(rp, 3)
        if rg: print("   ", fmt(rp), "light elevation", rg)
