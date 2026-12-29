"""Exact positions of the six Parry arcs, the parhelion and the tangent arc in the solar vertical (n = 1.31, untilted crystals)."""
import math
D = math.pi / 180; N = 1.31; TA = 21.84
FACE = {3: 0, 4: 60, 5: 120, 6: 180, 7: -120, 8: -60}       # normals in the solar vertical, degrees from up towards the light
ARCS = {"upper shallowcave": ("35", 3, 7), "lower shallowcave": ("64", 6, 8), "upper deepcave": ("53", 5, 3), "lower deepcave": ("46", 4, 6), "upper vex": ("48", 4, 8), "lower vex": ("57", 5, 7)}
def arc(name, h):
    """elevation of the arc's vertex for light at elevation h, or None"""
    if h is None or not -90 <= h <= 90: return None
    _, a, b = ARCS[name]; nx, nz = math.sin(FACE[a] * D), math.cos(FACE[a] * D); dx, dz = -math.cos(h * D), -math.sin(h * D)
    c = -(dx * nx + dz * nz)
    if c <= 0: return None
    k = c / N - math.sqrt(1 - (1 - c * c) / N ** 2); vx, vz = dx / N + k * nx, dz / N + k * nz
    nx, nz = math.sin(FACE[b] * D), math.cos(FACE[b] * D); c = vx * nx + vz * nz; q = 1 - N * N * (1 - c * c)
    if c <= 0 or q < 0: return None
    k = math.sqrt(q) - N * c; ox, oz = N * vx + k * nx, N * vz + k * nz
    return math.atan2(-oz, -ox) / D
def tangent(up): return lambda h: h + (TA if up else -TA) if -90 <= h + (TA if up else -TA) <= 90 else None
def zenith(h): return math.degrees(math.asin(math.sqrt(N * N - math.cos(h * D) ** 2))) if 0 < h and N * N - math.cos(h * D) ** 2 < 1 else None
GRID = [k / 20 for k in range(-1800, 1801)]
def pair(f, g):
    """light range and least distance from the light for f then g"""
    o = [(abs(e2 - h), h) for h in GRID for e in [f(h)] if e is not None for e2 in [g(e)] if e2 is not None]
    return None if not o else (min(h for _, h in o), max(h for _, h in o), *min(o))
