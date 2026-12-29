"""Ray geometry of the spinning orientations (direction only, n = 1.31, any convex cross-section).
classic Lowitz: the horizontal spin axis a runs through two prism edges, parallel to faces 3 and 6. At spin angle 0 the crystal is a plate, at 90° a Parry crystal with face 3 on top or bottom.
alternate Lowitz: a runs through faces 3 and 6. At spin 0 a plate, at 90° an alternate Parry crystal: 3 and 6 vertical, an edge on top.
A raypath is a tuple of faces; basal faces 1 and 2; an external reflection has one face."""
import numpy as np
N = 1.31
D = np.pi / 180

def frame(phi, rho):
    """a = spin axis, c = crystal axis, m = c x a direction in the prism plane; phi = azimuth of a, rho = spin angle (degrees, arrays)"""
    phi, rho = np.broadcast_arrays(np.asarray(phi, float) * D, np.asarray(rho, float) * D)
    z0 = np.zeros_like(phi)
    a = np.stack([np.cos(phi), np.sin(phi), z0], -1)
    u = np.stack([-np.sin(phi), np.cos(phi), z0], -1)
    z = np.stack([z0, z0, z0 + 1], -1)
    c = np.cos(rho)[..., None] * z + np.sin(rho)[..., None] * u
    m = -np.sin(rho)[..., None] * z + np.cos(rho)[..., None] * u
    return a, c, m
def normals(kind, phi, rho):
    a, c, m = frame(phi, rho)
    x, y = (m, a) if kind == "classic" else (a, m)
    n = {1: c, 2: -c}
    for k in range(3, 9):
        t = (k - 3) * 60 * D
        n[k] = np.cos(t) * x + np.sin(t) * y
    return n
def sun(h): return np.array([np.cos(h * D), 0, np.sin(h * D)])
def dot(p, q): return np.sum(p * q, -1)

def trace(kind, path, h, phi, rho):
    """sky direction where the light is seen, and whether the path is open"""
    n = normals(kind, phi, rho); d = np.broadcast_to(-sun(h), n[1].shape)
    if len(path) == 1:
        q = n[path[0]]; k = dot(d, q); return -(d - 2 * k[..., None] * q), k < -1e-9
    q = n[path[0]]; ci = -dot(d, q); ok = ci > 1e-9
    k = 1 - (1 - ci ** 2) / N ** 2
    d = d / N + (ci / N - np.sqrt(k))[..., None] * q
    for f in path[1:-1]:
        q = n[f]; k = dot(d, q); ok = ok & (k > 1e-9); d = d - 2 * k[..., None] * q
    q = n[path[-1]]; ci = dot(d, q); k = 1 - N ** 2 * (1 - ci ** 2); ok = ok & (ci > 1e-9) & (k > 0)
    d = N * d + (np.sqrt(np.clip(k, 0, None)) - N * ci)[..., None] * q
    return -d, ok

PHI, RHO = np.meshgrid(np.arange(0, 360, 1.0), np.arange(-180, 180, 1.0))
def dist(v, h): return np.degrees(np.arccos(np.clip(v @ sun(h), -1, 1)))
def elev(v): return np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1)))
def azim(v): return np.degrees(np.arctan2(v[..., 1], v[..., 0]))
def clock(v, h):
    """position angle around the light source: 0 = straight above, 90 = to the side, 180 = straight below"""
    s = sun(h); up = np.array([-np.sin(h * D), 0, np.cos(h * D)])
    return np.degrees(np.arctan2(np.abs(v[..., 1]), v @ up))
def nearest(kind, path, h, phi=PHI, rho=RHO):
    """least distance from the light source, refined; and the grid points within 0.03° of it"""
    v, ok = trace(kind, path, h, phi, rho)
    if not ok.any(): return None
    d = np.where(ok, dist(v, h), 999)
    i = np.unravel_index(np.argmin(d), d.shape); p, r, w = phi[i], rho[i], 1.0
    for _ in range(6):
        P, R = np.meshgrid(p + np.linspace(-w, w, 21), r + np.linspace(-w, w, 21))
        v2, ok2 = trace(kind, path, h, P, R); d2 = np.where(ok2, dist(v2, h), 999); j = np.unravel_index(np.argmin(d2), d2.shape)
        p, r, w = P[j], R[j], w / 5
    return d2.min(), v, ok, d
