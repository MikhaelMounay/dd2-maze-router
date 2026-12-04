# Points expanded over all rip-up attempts, Lee against A*, on the generated grids.
# Reads: experiments/gen_*.txt (grid size)
#        experiments/results/baseline/gen_*_stats.txt and experiments/results/astar/gen_*_stats.txt
# Writes: figures/expanded_vs_size.png
import os
from common import RESULTS, VARIANT_STYLE, generated_cases, read_stats, save, setup_matplotlib

plt = setup_matplotlib()
cases = generated_cases()
labels = ["%d×%d" % (w, h) for name, w, h in cases]
x = list(range(len(cases)))

fig, ax = plt.subplots(figsize=(13.6, 6.6))
for variant in ["baseline", "astar"]:
    colour, marker, label = VARIANT_STYLE[variant]
    values = []
    for name, w, h in cases:
        values.append(read_stats(os.path.join(RESULTS, variant, name + "_stats.txt"))["all_expanded"])
    print(label, values)
    ax.plot(x, values, color=colour, marker=marker, lw=3, ms=10, label=label)
    for i in range(len(values)):
        offset = 12 if variant == "baseline" else -24
        ax.annotate("{:,}".format(values[i]), (i, values[i]), textcoords="offset points",
                    xytext=(0, offset), ha="center", fontsize=13, color=colour)

ax.set_yscale("log")
ax.set_ylim(10, 500000)
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_xlabel("generated grid (W × H, 3 layers)")
ax.set_ylabel("points expanded, all rip-up attempts")
ax.grid(axis="y", color="#DDD8CC", lw=0.8)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
save(fig, "expanded_vs_size.png")
