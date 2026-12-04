# Shared helpers for the figure scripts: paths, reading the stats files, and the chart style.
# Every figure is made only from files that are already in this repository.
import os
import re
import sys

REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FIGURES = os.path.join(REPO, "figures")
RESULTS = os.path.join(REPO, "experiments", "results")
sys.path.insert(0, REPO)   # so router.py, run.py and draw.py can be imported

NAVY = "#14213D"
ORANGE = "#C8561F"
BLUE = "#2F6FB5"
GREEN = "#3A8F5C"
BACKGROUND = "#F7F5F0"
LAYER_COLOURS = {1: BLUE, 2: ORANGE, 3: GREEN}

VARIANT_STYLE = {
    "baseline": (NAVY, "o", "Lee (baseline)"),
    "astar": (ORANGE, "s", "A*"),
    "short_first": (BLUE, "^", "Shortest nets first"),
    "mst_pins": (GREEN, "D", "MST pin order"),
}


def read_stats(path):
    # reads a *_stats.txt file written by run.py or experiments/run.py
    text = open(path, encoding="utf-8-sig").read()
    stats = {}
    stats["order"] = re.search(r"order: (.*?) \|", text).group(1).split()
    stats["rip_ups"] = int(re.search(r"rip-ups: (\d+)", text).group(1))
    stats["cost"] = int(re.search(r"total cost: (\d+)", text).group(1))
    stats["wl"] = int(re.search(r"WL: (\d+)", text).group(1))
    stats["vias"] = int(re.search(r"vias: (\d+)", text).group(1))

    # these two lines are only written by experiments/run.py
    match = re.search(r"time: ([\d.]+) s", text)
    stats["time"] = float(match.group(1)) if match else None
    match = re.search(r"all attempts: expanded (\d+), labelled (\d+)", text)
    stats["all_expanded"] = int(match.group(1)) if match else None

    stats["branches"] = []   # (net, branch number, expanded, labelled) for the attempt that worked
    for m in re.finditer(r"(\S+) branch (\d+): expanded (\d+), labelled (\d+)", text):
        stats["branches"].append((m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))))
    return stats


def generated_cases():
    # the generated inputs in experiments/, smallest grid first: (name, width, height)
    cases = []
    folder = os.path.join(REPO, "experiments")
    for name in os.listdir(folder):
        if name.startswith("gen_") and name.endswith(".txt"):
            with open(os.path.join(folder, name)) as file:
                for line in file:
                    words = line.split()
                    if len(words) == 3 and words[0] == ".grid":
                        cases.append((name[:-4], int(words[1]), int(words[2])))
    cases.sort(key=lambda case: case[1] * case[2])
    return cases


def setup_matplotlib():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    names = [f.name for f in font_manager.fontManager.ttflist]
    font = "Inter" if "Inter" in names else "DejaVu Sans"   # same data either way, only the look changes
    plt.rcParams.update({
        "font.family": font, "font.size": 15,
        "axes.edgecolor": "#9AA3AE", "axes.labelcolor": "#3D4A5C",
        "xtick.color": "#3D4A5C", "ytick.color": "#3D4A5C",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.facecolor": BACKGROUND, "figure.facecolor": BACKGROUND, "savefig.facecolor": BACKGROUND,
    })
    return plt


def save(fig, name):
    os.makedirs(FIGURES, exist_ok=True)
    path = os.path.join(FIGURES, name)
    fig.savefig(path, dpi=150, metadata={"Software": None})   # no version stamp, so reruns give the same file
    print("wrote", os.path.relpath(path, REPO))


def dr3_effect_on_bus():
    # Routes bus.txt with the main router's code in the order from output/bus_stats.txt.
    # For every branch it also routes the same branch on the same grid with DR3 switched off,
    # and returns [(net, branch number, cost with DR3, cost without DR3, branch with DR3, branch without DR3)].
    import router
    import run
    width, height, via_cost, blocked_points, nets = run.read_input(os.path.join(REPO, "tests", "maze", "visible", "bus.txt"))
    order = read_stats(os.path.join(REPO, "output", "bus_stats.txt"))["order"]
    pins_of_net = dict(nets)
    grid = router.make_grid(width, height, via_cost, blocked_points, nets)
    real_via_check = router.is_valid_via

    def branch_cost(branch):
        cost = 0
        for i in range(1, len(branch)):
            cost += via_cost if branch[i][2] != branch[i - 1][2] else 1
        return cost

    results = []
    routes = {}
    for net_name in order:
        pins = pins_of_net[net_name]
        tree = set([pins[0]])
        connected = [pins[0]]
        branches = []
        for number, target in enumerate(pins[1:], start=1):
            avoid = set(p for p in pins if p not in connected and p != target)
            cost_at = router.lees_algorithm(grid, net_name, tree, target, avoid)
            with_dr3 = router.trace_back(grid, cost_at, target, net_name, avoid)

            router.is_valid_via = lambda *args: True     # DR3 off, same grid, same tree
            cost_at = router.lees_algorithm(grid, net_name, tree, target, avoid)
            without_dr3 = router.trace_back(grid, cost_at, target, net_name, avoid)
            router.is_valid_via = real_via_check          # DR3 back on

            results.append((net_name, number, branch_cost(with_dr3), branch_cost(without_dr3), with_dr3, without_dr3))
            branches.append(with_dr3)
            for point in with_dr3:
                tree.add(point)
            connected.append(target)
        router.save_net(grid, net_name, branches)
        routes[net_name] = branches

    # the routes made here must be exactly the ones the router printed to output/bus_routes.txt
    if routes != run.read_routes(os.path.join(REPO, "output", "bus_routes.txt")):
        raise SystemExit("re-routing bus.txt did not reproduce output/bus_routes.txt")
    return results
