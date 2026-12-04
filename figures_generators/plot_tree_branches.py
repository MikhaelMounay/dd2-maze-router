# tree.txt as routed in the expected output, each branch in its own colour.
# Reads: tests/maze/visible/tree.txt, output/tree_routes.txt
#        (same routes as tests/maze/expected/tree.out, checked below)
# Writes: figures/tree_branches.png
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import os
from common import BLUE, GREEN, NAVY, ORANGE, REPO, save, setup_matplotlib   # first: adds the repo to the path
import run

plt = setup_matplotlib()
plt.rcParams.update({"axes.facecolor": "#FBFAF7", "figure.facecolor": "#FBFAF7", "savefig.facecolor": "#FBFAF7"})

width, height, via_cost, blocked_points, nets = run.read_input(os.path.join(REPO, "tests", "maze", "visible", "tree.txt"))
net_name, pins = nets[0]
routes = run.read_routes(os.path.join(REPO, "output", "tree_routes.txt"))
expected = run.read_routes(os.path.join(REPO, "tests", "maze", "expected", "tree.out"))
assert routes == expected, "output/tree_routes.txt does not match the expected tree.out"
branches = routes[net_name]
colours = [BLUE, ORANGE, GREEN, NAVY]

fig, ax = plt.subplots(figsize=(9, 8.2))
ax.set_xlim(-1.3, width - 0.3)
ax.set_ylim(-1.3, height - 0.3)
ax.set_aspect("equal")
ax.axis("off")
for x in range(width):
    ax.plot([x, x], [0, height - 1], color="#E4DFD4", lw=0.8, zorder=0.5)
    ax.text(x, -0.6, str(x), ha="center", va="center", fontsize=12, color="#5F6B7A")
for y in range(height):
    ax.plot([0, width - 1], [y, y], color="#E4DFD4", lw=0.8, zorder=0.5)
    ax.text(-0.6, y, str(y), ha="center", va="center", fontsize=12, color="#5F6B7A")
ax.text((width - 1) / 2, -1.15, "x", ha="center", fontsize=13, color="#5F6B7A")
ax.text(-1.2, (height - 1) / 2, "y", va="center", fontsize=13, color="#5F6B7A")

for x, y, layer in blocked_points:
    ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, color="#E3D9C6", zorder=0))
layers = sorted(set(l for x, y, l in blocked_points))
xs = [x for x, y, l in blocked_points]
ys = [y for x, y, l in blocked_points]
if blocked_points:
    ax.text(sum(xs) / len(xs), sum(ys) / len(ys), "M%s block" % "/M".join(str(l) for l in layers),
            ha="center", fontsize=13, color="#5F6B7A")

for k, branch in enumerate(branches):
    for i in range(1, len(branch)):
        p, q = branch[i - 1], branch[i]
        if p[2] == q[2]:
            ax.plot([p[0], q[0]], [p[1], q[1]], color=colours[k % len(colours)], lw=6, zorder=3,
                    solid_capstyle="round", ls="-" if p[2] == 1 else (0, (1.5, 1)))
        else:
            ax.add_patch(Rectangle((p[0] - 0.2, p[1] - 0.2), 0.4, 0.4, facecolor="white", edgecolor=NAVY, lw=2, zorder=5))

for n, (x, y, layer) in enumerate(pins, start=1):
    ax.plot(x, y, "o", ms=22, mfc="#FBFAF7", mec=NAVY, mew=2.5, zorder=6)
    ax.text(x, y, str(n), ha="center", va="center", fontsize=14, fontweight="bold", zorder=7)

start = branches[1][0]
ax.annotate("branch 2 starts\nhere, on branch 1", (start[0], start[1]), xytext=(start[0] + 0.6, start[1] + 1.6),
            fontsize=13, arrowprops=dict(arrowstyle="->", color=NAVY))

wl, vias = run.count_wires_and_vias(branches)
print(net_name, "WL", wl, "vias", vias, "cost", wl + via_cost * vias)
legend = [Line2D([], [], color=colours[k], lw=6, label="branch %d" % (k + 1)) for k in range(len(branches))]
legend.append(Line2D([], [], color="#5F6B7A", lw=4, ls=(0, (1.5, 1)), label="dotted: on M2"))
legend.append(Line2D([], [], marker="s", ls="", mfc="white", mec=NAVY, ms=10, label="via"))
ax.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False, fontsize=13)
fig.tight_layout()
save(fig, "tree_branches.png")
