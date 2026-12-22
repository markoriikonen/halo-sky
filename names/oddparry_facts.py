"""Odd radius Parry arcs: pyramidal crystals in Parry orientation (c-axis horizontal, prism face 3 up, 6 down).
Crystal frame: x = c-axis (basal 1 at +x, 2 at -x), z up. Prism k normals in the yz plane; pyramid jk = face at the j end beside prism k."""
import math, itertools
import numpy as np

n = 1.31
PYR = math.radians(61.96)                      # pyramid face inclination to the basal plane
ANG = {3: 90, 4: 30, 5: -30, 6: -90, 7: -150, 8: 150}
FACES = [1, 2] + list(range(3, 9)) + list(range(13, 19)) + list(range(23, 29))

def N(f):
    if f == 1: return np.array([1.0, 0, 0])
    if f == 2: return np.array([-1.0, 0, 0])
    k = f % 10; a = math.radians(ANG[k]); p = np.array([0, math.cos(a), math.sin(a)])
    if f < 10: return p
    return math.sin(PYR) * p + math.cos(PYR) * np.array([1.0 if f < 20 else -1.0, 0, 0])

SIDE_L = {3: 3, 4: 8, 5: 7, 6: 6, 7: 5, 8: 4}
SIDE_M = {3: 6, 4: 5, 5: 4, 6: 3, 7: 8, 8: 7}
def side_map(m):
    return lambda f: f if f < 3 else (f // 10) * 10 + m[f % 10]
L = side_map(SIDE_L)
C = lambda f: {1: 2, 2: 1}.get(f, f + 10 if 13 <= f <= 18 else f - 10 if 23 <= f <= 28 else f)
M = side_map(SIDE_M)
SYMS = [lambda f: f, L, C, lambda f: L(C(f))]

def fmt(rp): return "-".join(str(f) for f in rp)
def canon(rp): return min(tuple(s(f) for f in rp) for s in SYMS)
def mir(rp): return tuple(M(f) for f in rp)
def rev(rp): return tuple(reversed(rp))

def wedge(a, b): return 180 - math.degrees(math.acos(np.clip(N(a) @ N(b), -1, 1)))
def mindev(alpha): return 2 * math.degrees(math.asin(n * math.sin(math.radians(alpha / 2)))) - alpha
RADII = [9, 18, 20, 23, 24, 35]
WEDGES = {28.0: 9, 52.4: 18, 56.0: 20, 62.0: 23, 63.8: 24, 80.2: 35}
def radius_of(a, b):
    al = wedge(a, b)
    for w, r in WEDGES.items():
        if abs(al - w) < 0.3: return r
    return None

# ---- direction-only trace
def refract(d, nv, eta):
    ci = -nv @ d; k = 1 - eta ** 2 * (1 - ci ** 2)
    if k < 0: return None
    return eta * d + (eta * ci - math.sqrt(k)) * nv
def trace(rp, d):
    if N(rp[0]) @ d >= 0: return None
    t = refract(d, N(rp[0]), 1 / n)
    for f in rp[1:-1]:
        if N(f) @ t <= 1e-9: return None
        t = t - 2 * (t @ N(f)) * N(f)
    if N(rp[-1]) @ t <= 1e-9: return None
    return refract(t, -N(rp[-1]), n)

def sky(rp, h, steps=1440):
    """sky points (elevation, azimuth from the sun, signed) for light elevation h; crystal azimuth phi over the circle"""
    out = []
    s = np.array([math.cos(math.radians(h)), 0, math.sin(math.radians(h))])
    for phi in np.linspace(0, 2 * math.pi, steps, endpoint=False):
        B = np.array([[math.cos(phi), math.sin(phi), 0], [-math.sin(phi), math.cos(phi), 0], [0, 0, 1.0]])
        o = trace(rp, B @ -s)
        if o is None: continue
        p = -(B.T @ o)
        out.append((math.degrees(math.asin(np.clip(p[2], -1, 1))), math.degrees(math.atan2(p[1], p[0])), phi))
    return out
def hrange(rp, step=1):
    ok = [h for h in range(-90, 91, step) if sky(rp, h, 360)]
    return (min(ok), max(ok)) if ok else None

# ---- enumeration
def all_raypaths():
    out = {}
    for a, b in itertools.permutations(FACES, 2):
        if a < 10 and b < 10: continue                  # prism/basal only: 22° and 46° arcs
        r = radius_of(a, b)
        if r: out.setdefault(canon((a, b)), r)
    return out

if __name__ == "__main__":
    rps = all_raypaths()
    by_r = {}
    for rp, r in rps.items(): by_r.setdefault(r, []).append(rp)
    for r in RADII:
        print(f"== {r}°: {len(by_r[r])} classes")
        for rp in sorted(by_r[r]):
            print("  ", fmt(rp), "MIR", fmt(canon(mir(rp))), "rev", fmt(canon(rev(rp))), "range", hrange(rp, 2))
