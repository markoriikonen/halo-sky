"""Checks behind the Ounasvaara tables: MIR pairs, extensions, flip raypaths (algebra) and a direction-only sky trace."""
import numpy as np

n = 1.31
ANG = {"3": 90, "4": 30, "5": -30, "6": -90, "7": -150, "8": 150}
def N(f):
    if f == "1": return np.array([1.0, 0, 0])
    if f == "2": return np.array([-1.0, 0, 0])
    a = np.radians(ANG[f]); return np.array([0, np.cos(a), np.sin(a)])
def R(f): v = N(f); return np.eye(3) - 2 * np.outer(v, v)
M = np.diag([1.0, 1, -1])           # mirror through the horizontal plane
L = np.diag([1.0, -1, 1])           # 4<->8, 5<->7
C = np.diag([-1.0, 1, 1])           # 1<->2
SYM = {"I": (np.eye(3), str.maketrans("", "")), "L": (L, str.maketrans("4857", "8475")),
       "C": (C, str.maketrans("12", "21")), "LC": (L @ C, str.maketrans("485712", "847521"))}
MIRT = str.maketrans("364587", "635478")

def G(rp):
    g = np.eye(3)
    for f in rp[1:-1]: g = R(f) @ g
    return g
def is_flip(parent, fl):
    """fl draws the parent mirrored through the horizon: same entry, MIR exit and G' = S M G S for one crystal symmetry S"""
    for k, (S, tr) in SYM.items():
        if fl[0] == parent[0].translate(tr) and fl[-1] == parent[-1].translate(MIRT).translate(tr) and np.allclose(G(fl), S @ M @ G(parent) @ S):
            return k
    return None

def refract(d, nv, eta):
    ci = -nv @ d; k = 1 - eta**2 * (1 - ci**2)
    if k < 0: return None
    return eta * d + (eta * ci - np.sqrt(k)) * nv
def trace(rp, d):
    if N(rp[0]) @ d >= 0: return None
    t = refract(d, N(rp[0]), 1 / n)
    for f in rp[1:-1]:
        if N(f) @ t <= 0: return None
        t = R(f) @ t
    if N(rp[-1]) @ t <= 0: return None
    return refract(t, -N(rp[-1]), n)

def sky(rp, h, steps=720):
    pts = []
    s = np.array([np.cos(np.radians(h)), 0, np.sin(np.radians(h))])
    for phi in np.linspace(0, 2 * np.pi, steps, endpoint=False):
        xc = np.array([np.cos(phi), np.sin(phi), 0]); yc = np.array([-np.sin(phi), np.cos(phi), 0]); zc = np.array([0, 0, 1.0])
        B = np.array([xc, yc, zc])
        o = trace(rp, B @ -s)
        if o is None: continue
        p = -(B.T @ o)
        pts.append((np.degrees(np.arcsin(np.clip(p[2], -1, 1))), np.degrees(abs(np.arctan2(p[1], p[0])))))
    return pts

if __name__ == "__main__":
    SUP = {"A1": "351", "A2": "641", "B1": "481", "B2": "571"}
    INF = {"A1": "146", "A2": "153", "B1": "148", "B2": "157"}
    ADJ = {"351": "381", "641": "671", "481": "451", "571": "541", "146": "176", "153": "183", "148": "178", "157": "187"}
    FL = {"351": "3761,3681,3571", "641": "6831,6371,6481", "481": "4671,4751,4861", "571": "5381,5841,5731",
          "146": "1463,1653,1573", "153": "1536,1346,1468", "148": "1485,1835,1375", "157": "1574,1764,1684"}
    for nm, rp in list(SUP.items()) + list(INF.items()):
        a = ADJ[rp]
        print(nm, rp, "flips:", [(f, is_flip(rp, f)) for f in FL[rp].split(",")],
              "| adj", a, "same map as main?", any(np.allclose(G(a), S @ G(rp) @ S) and a[0] == rp[0].translate(tr) and a[-1] == rp[-1].translate(tr) for S, tr in SYM.values()))
    print("sun-elevation ranges (direction-only), and sky elevation of the arc at a few sun elevations:")
    for nm, rp in list(SUP.items()) + list(INF.items()):
        ok = [h for h in range(-90, 91) if sky(rp, h, 360)]
        rng = f"{min(ok)}..{max(ok)}" if ok else "none"
        out = []
        for h in (5, 15, 25, 45, 60, -10, -60):
            p = sky(rp, h)
            if p: out.append(f"h{h}: el {min(e for e, _ in p):.0f}..{max(e for e, _ in p):.0f} az {min(a for _, a in p):.0f}..{max(a for _, a in p):.0f}")
        print(nm, rp, "range", rng, "|", "; ".join(out))
