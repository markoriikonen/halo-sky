
import numpy as np
NI = 1.31
DEG = np.pi/180
ANG = {k: (k-3)*60.0 for k in range(3, 9)}

def frames(phi, psi):
    phi = np.asarray(phi)*DEG; psi = np.asarray(psi)*DEG
    c = np.stack([np.cos(phi), np.sin(phi), np.zeros_like(phi)], -1)
    up = np.zeros_like(c); up[..., 2] = 1
    hz = np.cross(c, up)
    e1 = np.cos(psi)[..., None]*up + np.sin(psi)[..., None]*hz
    e2 = -np.sin(psi)[..., None]*up + np.cos(psi)[..., None]*hz
    return c, e1, e2

def normal(face, c, e1, e2):
    if face in (1, 2):
        return c if face == 1 else -c
    a = ANG[face]*DEG
    return np.cos(a)*e1 + np.sin(a)*e2

def dot(a, b): return np.sum(a*b, -1)

def trace_dir(rp, h, phi, psi):
    """Direction-only trace: entry lit, each next face ahead, no total reflection at exit.
    Any convex cross-section with the hexagon's face directions may realise it (no blocking by a regular hexagon)."""
    phi, psi = np.broadcast_arrays(np.asarray(phi, float), np.asarray(psi, float))
    c, e1, e2 = frames(phi, psi)
    s = np.array([np.cos(h*DEG), 0, np.sin(h*DEG)])
    t = -np.broadcast_to(s, c.shape)
    N = normal(rp[0], c, e1, e2)
    cosi = -dot(t, N)
    valid = cosi > 1e-9
    eta = 1/NI
    k = 1 - eta**2*(1 - cosi**2)
    d = eta*t + (eta*cosi - np.sqrt(np.clip(k, 0, None)))[..., None]*N
    for f in rp[1:-1]:
        if f in (1, 2):
            N = np.sign(dot(d, c))[..., None]*c
        else:
            N = normal(f, c, e1, e2)
        valid &= dot(d, N) > 1e-9
        d = d - 2*dot(d, N)[..., None]*N
    N = normal(rp[-1], c, e1, e2)
    cosi = dot(d, N)
    valid &= cosi > 1e-9
    k = 1 - NI**2*(1 - cosi**2)
    valid &= k > 0
    out = NI*d + (-NI*cosi + np.sqrt(np.clip(k, 0, None)))[..., None]*N
    out /= np.linalg.norm(out, axis=-1, keepdims=True)
    return -out, valid

def parse(s): return [int(ch) for ch in str(s)]

def targets(h):
    ch, sh = np.cos(h*DEG), np.sin(h*DEG)
    return {"helic": np.array([ch, 0, sh]), "fliphelic": np.array([ch, 0, -sh]),
            "anthelic": np.array([-ch, 0, sh]), "flipanthelic": np.array([-ch, 0, -sh])}

def signed_rot(T, p, c):
    Tp = T[None, :] - (c @ T)[:, None]*c
    pp = p - dot(p, c)[..., None]*c
    return np.degrees(np.arctan2(dot(c, np.cross(Tp, pp)), dot(Tp, pp)))

def summarise(hs, flags):
    out = []; start = None
    for i, (h, f) in enumerate(zip(hs, flags)):
        if f and start is None: start = h
        if (not f or i == len(hs)-1) and start is not None:
            out.append((float(start), float(h if f else hs[i-1]))); start = None
    return out
