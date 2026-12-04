# Points labelled per branch on bus.txt (report item 4), Lee against A*, for the attempt that worked.
# Labelled = given a cost by the search, the count the handout asks for.
# Reads: experiments/results/baseline/bus_stats.txt and experiments/results/astar/bus_stats.txt
#        tests/maze/visible/bus.txt, output/bus_stats.txt and output/bus_routes.txt, to label the
#        branches that cost more with DR3 (each branch re-routed on the same grid with DR3 off)
# Writes: figures/bus_branches.png
import os
from common import NAVY, ORANGE, RESULTS, dr3_effect_on_bus, read_stats, save, setup_matplotlib

dr3_extra = {}
for net, number, with_dr3, without_dr3, branch, other in dr3_effect_on_bus():
    if with_dr3 > without_dr3:
        dr3_extra[(net, number)] = with_dr3 - without_dr3
print("branches that DR3 makes dearer:", dr3_extra)

plt = setup_matplotlib()
lee = read_stats(os.path.join(RESULTS, "baseline", "bus_stats.txt"))["branches"]
astar = read_stats(os.path.join(RESULTS, "astar", "bus_stats.txt"))["branches"]

# both runs must have routed the same branches in the same order
if [b[:2] for b in lee] != [b[:2] for b in astar]:
    raise SystemExit("baseline and astar routed different branches, the bars would not match")

fig, ax = plt.subplots(figsize=(13.6, 6.4))
width = 0.4
for i in range(len(lee)):
    ax.bar(i - width / 2, lee[i][3], width, color=NAVY, label="Lee (baseline)" if i == 0 else None)
    ax.bar(i + width / 2, astar[i][3], width, color=ORANGE, label="A*" if i == 0 else None)
    if (lee[i][0], lee[i][1]) in dr3_extra:
        ax.annotate("DR3\n+%d" % dr3_extra[(lee[i][0], lee[i][1])], (i, max(lee[i][3], astar[i][3])),
                    textcoords="offset points", xytext=(0, 10), ha="center", fontsize=12, color=ORANGE)

print("Lee expanded", sum(b[2] for b in lee), "labelled", sum(b[3] for b in lee))
print("A*  expanded", sum(b[2] for b in astar), "labelled", sum(b[3] for b in astar))

ax.set_xticks(list(range(len(lee))))
ax.set_xticklabels(["%s.%d" % (b[0], b[1]) for b in lee], fontsize=13)
ax.set_xlabel("branch (net.branch, in routing order)")
ax.set_ylabel("points labelled")
ax.grid(axis="y", color="#DDD8CC", lw=0.8)
ax.legend(frameon=False)
fig.tight_layout()
save(fig, "bus_branches.png")
