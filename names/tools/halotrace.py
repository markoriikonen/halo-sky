import numpy as np

NI = 1.31

DEG = np.pi/180

APO = np.cos(30*DEG)

ANG = {k: (k-3)*60.0 for k in range(3, 9)}

N2 = {k: np.array([np.cos(ANG[k]*DEG), np.sin(ANG[k]*DEG)]) for k in ANG}

T2 = {k: np.array([-N2[k][1], N2[k][0]]) for k in ANG}

_tabcache = {}

def feas_table(prism_seq, step=0.02, npts=400):
    """fraction of entry points on the first face that realise the prism-face sequence, vs internal in-plane direction angle (deg)"""
    th = np.arange(0, 360, step)
    v0 = np.stack([np.cos(th*DEG), np.sin(th*DEG)], -1)            # (T,2)
    k0 = prism_seq[0]
    s = (np.arange(npts) + 0.5)/npts - 0.5
    P = APO*N2[k0][None, :] + s[:, None]*T2[k0][None, :]            # (S,2)
    frac = np.zeros(len(th))
    ok_dir = v0 @ N2[k0] < -1e-9
    for ti in np.nonzero(ok_dir)[0]:
        v = v0[ti].copy(); p = P.copy(); alive = np.ones(npts, bool); cur = k0
        for nxt in prism_seq[1:]:
            best_t = np.full(npts, np.inf); best_k = np.full(npts, -1)
            for k in ANG:
                if k == cur: continue
                vn = v @ N2[k]
                if vn <= 1e-12: continue
                t = (APO - p @ N2[k])/vn
                upd = (t > 1e-9) & (t < best_t)
                best_t[upd] = t[upd]; best_k[upd] = k
            alive &= best_k == nxt
            p = p + best_t[:, None]*v[None, :]
            v = v - 2*(v @ N2[nxt])*N2[nxt]
            cur = nxt
        frac[ti] = alive.mean()
    return th, frac


def frames(phi, psi):
    """lab vectors: c, e1 (crystal-frame 0-angle axis), e2. phi, psi arrays (deg), broadcast"""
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


def trace(rp, h, phi, psi, tables):
    """rp: list of faces. Returns apparent direction p (=-out), valid mask, feasibility fraction."""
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
    # in-plane internal angle in crystal frame -> 2D feasibility
    th = np.degrees(np.arctan2(dot(d, e2), dot(d, e1))) % 360
    thc, frac_tab = tables
    step = thc[1] - thc[0]
    frac = frac_tab[np.clip(np.round(th/step).astype(int) % len(thc), 0, len(thc)-1)]
    valid &= frac > 0
    for f in rp[1:-1]:
        if f in (1, 2):
            sgn = np.sign(dot(d, c)); N = sgn[..., None]*c           # basal face ahead
        else:
            N = normal(f, c, e1, e2)
        valid &= dot(d, N) > 1e-9
        d = d - 2*dot(d, N)[..., None]*N
    N = normal(rp[-1], c, e1, e2)
    cosi = dot(d, N)
    valid &= cosi > 1e-9
    k = 1 - NI**2*(1 - cosi**2)
    valid &= k > 0
    out = NI*d + (-NI*cosi + np.sqrt(np.clip(k, 0, None)))[..., None]*N   # refraction out: m=-N
    out /= np.linalg.norm(out, axis=-1, keepdims=True)
    return -out, valid, frac


def tables_for(rp):
    key = tuple(f for f in rp if f > 2)
    if key not in _tabcache:
        _tabcache[key] = feas_table(list(key))
    return _tabcache[key]


def parse(s): return [int(ch) for ch in str(s)]


def targets(h):
    ch, sh = np.cos(h*DEG), np.sin(h*DEG)
    return {"helic": np.array([ch, 0, sh]), "fliphelic": np.array([ch, 0, -sh]),
            "anthelic": np.array([-ch, 0, sh]), "flipanthelic": np.array([-ch, 0, -sh])}


def signed_rot(T, p, c):
    Tp = T - dot(T, c)[..., None]*c if T.ndim > 1 else T[None, :] - (c @ T)[:, None]*c
    pp = p - dot(p, c)[..., None]*c
    return np.degrees(np.arctan2(dot(c, np.cross(Tp, pp)), dot(Tp, pp)))


def summarise(hs, flags):
    """turn per-elevation booleans into range strings"""
    out = []; start = None
    for i, (h, f) in enumerate(zip(hs, flags)):
        if f and start is None: start = h
        if (not f or i == len(hs)-1) and start is not None:
            end = h if f else hs[i-1]
            out.append((start, end)); start = None
    return out


def fmt(rngs): return ", ".join(f"{a:+.1f}…{b:+.1f}" for a, b in rngs) if rngs else "–"
