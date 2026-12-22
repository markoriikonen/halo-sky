"""Plate orientation (c-axis vertical): kaleidoscopic raypaths for the 62° helic arc (pyramid mirror) and its fliphelic."""
import math, itertools
import numpy as np
n = 1.31; TH = math.radians(61.96)
FACES = [1, 2] + list(range(3, 9)) + list(range(13, 19)) + list(range(23, 29))
def N(f):
    if f == 1: return np.array([0, 0, 1.0])
    if f == 2: return np.array([0, 0, -1.0])
    a = math.radians((f % 10 - 3) * 60); p = np.array([math.cos(a), math.sin(a), 0])
    return p if f < 10 else math.sin(TH) * p + math.cos(TH) * np.array([0, 0, 1.0 if f < 20 else -1.0])
def R(v): v = v / np.linalg.norm(v); return np.eye(3) - 2 * np.outer(v, v)
def rotf(f, k): return f if f < 3 else (f // 10) * 10 + (f % 10 - 3 + k) % 6 + 3
def mirf(f): return f if f < 3 else (f // 10) * 10 + (3 - (f % 10 - 3)) % 6 + 3
SYMF = [lambda f, k=k: rotf(f, k) for k in range(6)] + [lambda f, k=k: rotf(mirf(f), k) for k in range(6)]
def canon(rp): return min(tuple(s(f) for f in rp) for s in SYMF)
def SM(s):  # 3x3 matrix of a face permutation symmetry (rotation/mirror about z)
    A = np.array([N(s(f)) for f in (3, 4, 1)]).T; B = np.array([N(f) for f in (3, 4, 1)]).T
    return A @ np.linalg.inv(B)
SYM = [SM(s) for s in SYMF]
M = np.diag([1.0, 1, -1])
T = {}
for nm, A in (("62° helic", R(N(13))), ("62° fliphelic", M @ R(N(13)))):
    for S in SYM: T[tuple(np.round(S @ A @ S.T, 6).ravel() + 0.0)] = nm
def refract(d, nv, eta):
    ci = -nv @ d; k = 1 - eta ** 2 * (1 - ci ** 2)
    return None if k < 0 else eta * d + (eta * ci - math.sqrt(k)) * nv
def trace(rp, d):
    if N(rp[0]) @ d >= 0: return None
    t = refract(d, N(rp[0]), 1 / n)
    for f in rp[1:-1]:
        if N(f) @ t <= 1e-9: return None
        t = t - 2 * (t @ N(f)) * N(f)
    if N(rp[-1]) @ t <= 1e-9: return None
    return refract(t, -N(rp[-1]), n)
def hrange(rp, step=3):
    ok = []
    for h in range(-90, 91, step):
        s = np.array([math.cos(math.radians(h)), 0, math.sin(math.radians(h))])
        for phi in np.linspace(0, 2 * math.pi, 240, endpoint=False):
            B = np.array([[math.cos(phi), math.sin(phi), 0], [-math.sin(phi), math.cos(phi), 0], [0, 0, 1.0]])
            if trace(rp, B @ -s) is not None: ok.append(h); break
    return (min(ok), max(ok)) if ok else None
if __name__ == "__main__":
    NK = {tuple(np.round(N(f), 6) + 0.0): f for f in FACES}
    found = {}
    for k in (1, 2, 3):
        for seq in itertools.product(FACES, repeat=k):
            if any(a == b for a, b in zip(seq, seq[1:])): continue
            G = np.eye(3)
            for f in seq: G = R(N(f)) @ G
            nm = T.get(tuple(np.round(G, 6).ravel() + 0.0))
            if not nm: continue
            for e in FACES:
                if e == seq[0]: continue
                x = NK.get(tuple(np.round(-G @ N(e), 6) + 0.0))
                if x and x != seq[-1]: found.setdefault(nm, set()).add(canon((e, *seq, x)))
    for nm in ("62° helic", "62° fliphelic"):
        rps = sorted(found.get(nm, []), key=lambda r: (len(r), r))
        work = [("-".join(map(str, r)), g) for r in rps[:40] if (g := hrange(r))][:8]
        print(nm, len(rps), "paths; working:", work)
