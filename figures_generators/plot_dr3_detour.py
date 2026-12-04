# N5 on bus.txt with and without DR3, routed on the same grid after the same nets.
# Reads: tests/maze/visible/bus.txt, output/bus_stats.txt (order), output/bus_routes.txt
# Writes: figures/dr3_n5.png
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import os
from common import BACKGROUND, LAYER_COLOURS, NAVY, REPO, dr3_effect_on_bus, save, setup_matplotlib   # first: adds the repo to the path
import run

NET = "N5"
plt = setup_matplotlib()

width, height, via_cost, blocked_points, nets = run.read_input(os.path.join(REPO, "tests", "maze", "visible", "bus.txt"))
routes = run.read_routes(os.path.join(REPO, "output", "bus_routes.txt"))
pins = dict(nets)[NET]

for net, number, cost_with, cost_without, branch_with, branch_without in dr3_effect_on_bus():
    if net == NET and number == 1:
        break
print(NET, "cost with DR3", cost_with, "without", cost_without)


def vias_of(branch):
    vias = []
    for i in range(1, len(branch)):
        if branch[i][2] != branch[i - 1][2]:
            x, y = branch[i][0], branch[i][1]
            vias.append((x, y, min(branch[i][2], branch[i - 1][2])))
    return vias


# the other nets' vias that DR3 measures the no-DR3 route against
blocking = []
for x, y, cut in vias_of(branch_without):
    for other, branches in routes.items():
        if other == NET:
            continue
        for b in branches:
            for vx, vy, vcut in vias_of(b):
                if vcut == cut and max(abs(vx - x), abs(vy - y)) <= 1 and (vx, vy, other) not in blocking:
                    blocking.append((vx, vy, other))
print("blocking vias:", blocking)
blocking_nets = sorted(set(name for vx, vy, name in blocking))

# blocks that cover every layer (the ones drawn here)
all_layers = set((x, y) for x, y, l in blocked_points if (x, y, 1) in blocked_points and (x, y, 2) in blocked_points and (x, y, 3) in blocked_points)


def wire_stats(branch):
    wl, vias = run.count_wires_and_vias([branch])
    return wl, vias


def panel(ax, branch, title, dashed):
    ax.set_xlim(-1.6, width + 1.6)
    ax.set_ylim(-1.7, height - 0.3)
    ax.set_aspect("equal")
    ax.axis("off")
    for x in range(width):
        ax.plot([x, x], [0, height - 1], color="#E4DFD4", lw=0.8, zorder=0.5)
        ax.text(x, -1.05, str(x), ha="center", va="center", fontsize=11, color="#5F6B7A")
    for y in range(height):
        ax.plot([0, width - 1], [y, y], color="#E4DFD4", lw=0.8, zorder=0.5)
        ax.text(-1.0, y, str(y), ha="center", va="center", fontsize=11, color="#5F6B7A")
    ax.text((width - 1) / 2, -1.6, "x", ha="center", fontsize=12, color="#5F6B7A")
    ax.text(-1.55, (height - 1) / 2, "y", va="center", fontsize=12, color="#5F6B7A")
    for x, y in all_layers:
        ax.add_patch(Rectangle((x - 0.5, y - 0.5), 1, 1, color="#B7B1A5", zorder=0))

    # the nets whose vias block N5, drawn thin and grey
    for name in blocking_nets:
        for b in routes[name]:
            for i in range(1, len(b)):
                if b[i][2] == b[i - 1][2]:
                    ax.plot([b[i - 1][0], b[i][0]], [b[i - 1][1], b[i][1]], color="#8C93A0", lw=2.5, zorder=2)

    for vx, vy, name in blocking:
        ax.add_patch(Rectangle((vx - 1.5, vy - 1.5), 3, 3, facecolor="#E9B8A3", edgecolor="none", alpha=0.55, zorder=0))
        ax.add_patch(Rectangle((vx - 0.25, vy - 0.25), 0.5, 0.5, facecolor=NAVY, zorder=5))
        ax.text(vx - 0.45, vy + 0.3, "%s via (%d, %d)" % (name, vx, vy), fontsize=12, ha="right", zorder=6,
                bbox=dict(boxstyle="round,pad=0.15", fc=BACKGROUND, ec="none", alpha=0.85))

    for i in range(1, len(branch)):
        p, q = branch[i - 1], branch[i]
        if p[2] == q[2]:
            ax.plot([p[0], q[0]], [p[1], q[1]], color=LAYER_COLOURS[p[2]], lw=5, zorder=3,
                    solid_capstyle="round", ls=(0, (2, 1.5)) if dashed else "-")
        else:
            ax.add_patch(Rectangle((p[0] - 0.22, p[1] - 0.22), 0.44, 0.44, facecolor="white", edgecolor=NAVY, lw=2, zorder=4))

    for k, (x, y, layer) in enumerate(pins):
        ax.plot(x, y, "o", ms=15, mfc=BACKGROUND, mec=NAVY, mew=2.5, zorder=6)
        ax.text(x, y + (0.55 if k == 0 else -0.8), "pin (%d, %d)" % (x, y), ha="center", fontsize=12, zorder=7,
                bbox=dict(boxstyle="round,pad=0.15", fc=BACKGROUND, ec="none", alpha=0.85))
    ax.set_title(title, fontsize=18, color=NAVY, pad=10)


fig, axes = plt.subplots(1, 2, figsize=(16, 6.6))
wl, vias = wire_stats(branch_without)
panel(axes[0], branch_without, "Without DR3: cost %d (WL %d, %d vias)" % (cost_without, wl, vias), True)
wl, vias = wire_stats(branch_with)
panel(axes[1], branch_with, "With DR3: cost %d (WL %d, %d vias)" % (cost_with, wl, vias), False)

legend = [Line2D([], [], color=LAYER_COLOURS[1], lw=5, label="M1 wire"),
          Line2D([], [], color=LAYER_COLOURS[2], lw=5, label="M2 wire"),
          Line2D([], [], color=LAYER_COLOURS[3], lw=5, label="M3 wire"),
          Line2D([], [], marker="s", ls="", mfc="white", mec=NAVY, ms=11, label="%s via" % NET),
          Line2D([], [], color="#8C93A0", lw=2.5, label=" and ".join(blocking_nets) + " wires"),
          Line2D([], [], marker="s", ls="", color="#E9B8A3", ms=16, label="no via of another net here"),
          Line2D([], [], marker="s", ls="", color="#B7B1A5", ms=16, label="block on all layers")]
fig.legend(handles=legend, loc="lower center", ncol=7, frameon=False, fontsize=12.5)
fig.tight_layout(rect=(0, 0.08, 1, 0.95))
save(fig, "dr3_n5.png")
