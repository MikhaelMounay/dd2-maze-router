# Points expanded over all rip-up attempts, Lee against A*, on the generated grids (linear scales).
# Reads: experiments/gen_*.txt (grid size)
#        experiments/results/baseline/gen_*_stats.txt and experiments/results/astar/gen_*_stats.txt
# Writes: figures/expanded_vs_size.png
import os
from common import RESULTS, VARIANT_STYLE, generated_cases, read_stats, save, setup_matplotlib

plt = setup_matplotlib()
cases = generated_cases()
# x is the number of grid points (3 layers), so the spacing shows how much the grid really grows
x = [3 * w * h for name, w, h in cases]

fig, ax = plt.subplots(figsize=(13.6, 6.6))
for variant in ["baseline", "astar"]:
    colour, marker, label = VARIANT_STYLE[variant]
    values = []
    for name, w, h in cases:
        values.append(read_stats(os.path.join(RESULTS, variant, name + "_stats.txt"))["all_expanded"])
    print(label, values)
    ax.plot(x, values, color=colour, marker=marker, lw=3, ms=10, label=label)
    # label only the biggest grids, the small ones sit on top of each other near zero
    first_label = len(values) - 3 if variant == "baseline" else len(values) - 2
    for i in range(first_label, len(values)):
        offset = (-10, 12) if variant == "baseline" else (12, 10)
        ax.annotate("{:,}".format(values[i]), (x[i], values[i]), textcoords="offset points",
                    xytext=offset, ha="right" if variant == "baseline" else "left", fontsize=13, color=colour)

ax.set_ylim(0, 190000)
ax.set_xlim(0, 4000)
ax.set_xticks(x)
ax.set_xticklabels(["%d×%d" % (w, h) for name, w, h in cases], fontsize=12)
secondary = ax.secondary_xaxis("top")
secondary.set_xticks(x)
secondary.set_xticklabels(["{:,}".format(v) for v in x], fontsize=11, color="#5F6B7A")
secondary.set_xlabel("grid points (W × H × 3)", color="#5F6B7A")
ax.set_xlabel("generated grid (W × H, 3 layers), placed by its number of points")
ax.set_ylabel("points expanded, all rip-up attempts")
ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, pos: "{:,}".format(int(v))))
ax.grid(axis="y", color="#DDD8CC", lw=0.8)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
save(fig, "expanded_vs_size.png")
