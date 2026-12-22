import sys, math, json
sys.path.insert(0, "/home/claude/names")
from oddparry_facts import all_raypaths, sky, hrange, fmt, canon, mir, rev, M, N
from oddparry_trace import polar
rps = all_raypaths()
UPPER = {3, 4, 8}
def side(f): return None if f < 3 else ("upper" if f % 10 in UPPER else "lower")
out = {}
for rp, r in sorted(rps.items(), key=lambda x: (x[1], x[0])):
    rg = hrange(rp, 1)
    tot = up = 0
    for h in range(rg[0], rg[1] + 1, 2):
        pp = polar(h, sky(rp, h, 240))
        tot += len(pp); up += sum(1 for d, p, e, a in pp if abs(p) < 90)
    f = up / tot
    fs = side(rp[0]) or side(rp[1])
    # flips: e-H-MIR(x), H in 3, 6
    fl = []
    for H in (3, 6):
        if H in (rp[0], M(rp[1])): continue
        frp = (rp[0], H, M(rp[1]))
        frg = hrange(frp, 2)
        if frg: fl.append((fmt(frp), frg))
    out[fmt(rp)] = dict(r=r, range=rg, f=round(f, 2), face=fs, flips=fl)
    print(f"{fmt(rp):6} {r:2}° range {str(rg):10} above {f:4.2f} face-side {fs:5}  flips {fl}")
json.dump(out, open("oddparry_side.json", "w"))
