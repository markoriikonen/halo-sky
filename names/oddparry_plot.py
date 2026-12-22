import sys, math
sys.path.insert(0, "/home/claude/names")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from oddparry_facts import all_raypaths, sky, fmt, canon, mir
from oddparry_trace import polar
rps = all_raypaths()
H = [-30, -10, 5, 20, 35, 50, 65]
cols = plt.cm.tab20.colors
for R in sorted(set(rps.values())):
    arcs = sorted([rp for rp, r in rps.items() if r == R])
    fig, axs = plt.subplots(1, len(H), figsize=(4 * len(H), 4.4))
    lim = R + 30
    for ax, h in zip(axs, H):
        t = [i / 100 * 2 * math.pi for i in range(101)]
        ax.plot([R * math.sin(a) for a in t], [R * math.cos(a) for a in t], color="0.8", lw=0.8)
        ax.axhline(0, color="0.9", lw=0.5)
        for i, rp in enumerate(arcs):
            pp = polar(h, sky(rp, h, 900))
            if not pp: continue
            ax.scatter([d * math.sin(math.radians(p)) for d, p, e, a in pp], [d * math.cos(math.radians(p)) for d, p, e, a in pp], s=1.2, color=cols[i % 20])
            d, p, e, a = min(pp)
            ax.annotate(fmt(rp), (d * math.sin(math.radians(p)), d * math.cos(math.radians(p))), fontsize=7, color=cols[i % 20])
        # horizon line in this frame: elevation 0 -> y = -h approx (near the sun)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal"); ax.set_title(f"{R}°  light elev {h}°", fontsize=9)
        ax.tick_params(labelsize=6)
    fig.tight_layout(); fig.savefig(f"plots/r{R}.png", dpi=70); plt.close(fig)
print("ok")
