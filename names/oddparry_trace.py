"""Sky geometry of the odd radius Parry arcs: positions relative to the light source, and plots for inspection."""
import math, json, sys
sys.path.insert(0, "/home/claude/names")
import numpy as np
from oddparry_facts import all_raypaths, sky, hrange, fmt, canon, mir, rev, RADII

def polar(h, pts):
    """sun-centred: angular distance d and position angle psi (0 = towards the zenith, +90 = right)"""
    s = np.array([math.cos(math.radians(h)), 0, math.sin(math.radians(h))])
    up = np.array([-math.sin(math.radians(h)), 0, math.cos(math.radians(h))])
    right = np.cross(up, s)
    out = []
    for e, a, phi in pts:
        p = np.array([math.cos(math.radians(e)) * math.cos(math.radians(a)), math.cos(math.radians(e)) * math.sin(math.radians(a)), math.sin(math.radians(e))])
        d = math.degrees(math.acos(np.clip(p @ s, -1, 1)))
        psi = math.degrees(math.atan2(p @ right, p @ up))
        out.append((d, psi, e, a))
    return out

if __name__ == "__main__":
    rps = all_raypaths()
    res = {}
    for rp, r in sorted(rps.items(), key=lambda x: (x[1], x[0])):
        rg = hrange(rp, 2)
        info = {"r": r, "range": rg, "at": {}}
        for h in (-45, -30, -15, -5, 5, 15, 30, 45, 60, 75):
            if not rg or not (rg[0] <= h <= rg[1]): continue
            pp = polar(h, sky(rp, h, 720))
            if not pp: continue
            dmin = min(pp); ups = sum(1 for d, psi, e, a in pp if abs(psi) < 90) / len(pp)
            info["at"][h] = dict(dmin=round(dmin[0], 1), psi_at_min=round(abs(dmin[1])), dmax=round(max(p[0] for p in pp), 1),
                                 psi=(round(min(abs(p[1]) for p in pp)), round(max(abs(p[1]) for p in pp))), frac_above=round(ups, 2))
        res[fmt(rp)] = info
        print(fmt(rp), r, rg, {h: (v["dmin"], v["psi_at_min"], v["psi"], v["frac_above"]) for h, v in info["at"].items()})
    json.dump(res, open("/home/claude/names/oddparry_trace.json", "w"))
