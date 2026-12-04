# Routing time of the four routers on the generated grids.
# Reads: experiments/gen_*.txt (grid size)
#        experiments/results/<variant>/gen_*_stats.txt for baseline, astar, short_first, mst_pins
# Writes: figures/time_vs_size.png
import os
from common import RESULTS, VARIANT_STYLE, generated_cases, read_stats, save, setup_matplotlib

plt = setup_matplotlib()
cases = generated_cases()
labels = ["%d×%d" % (w, h) for name, w, h in cases]
x = list(range(len(cases)))

fig, ax = plt.subplots(figsize=(13.6, 6.6))
for variant in ["baseline", "astar", "short_first", "mst_pins"]:
    colour, marker, label = VARIANT_STYLE[variant]
    values = []
    for name, w, h in cases:
        values.append(read_stats(os.path.join(RESULTS, variant, name + "_stats.txt"))["time"])
    print(label, values)
    ax.plot(x, values, color=colour, marker=marker, lw=3, ms=9, label=label)

ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.set_xlabel("generated grid (W × H, 3 layers)")
ax.set_ylabel("routing time (s), one run")
ax.grid(axis="y", color="#DDD8CC", lw=0.8)
ax.legend(frameon=False, loc="upper left")
fig.tight_layout()
save(fig, "time_vs_size.png")
