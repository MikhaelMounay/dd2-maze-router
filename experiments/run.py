# Runs the router with one of the variants. Same commands as the main run.py:
#   python run.py route FILE
#   python run.py draw FILE ROUTES
# The routes go to stdout (so grade.py can check them); the measurements go to stderr.
import importlib.util
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..")
sys.path.insert(1, REPO)   # so router.py and draw.py are found (after this folder)

import router
import draw

# ------------------------------------------------ choose ONE variant (uncomment it)
VARIANT = "baseline";    from router import route_all_nets
# VARIANT = "astar";       from astar import route_all_nets
# VARIANT = "short_first"; from short_first import route_all_nets
# VARIANT = "mst_pins";    from mst_pins import route_all_nets
# ------------------------------------------------

# run_experiments.py picks the variant with the VARIANT environment variable,
# which wins over the uncommented line above
if os.environ.get("VARIANT", VARIANT) != VARIANT:
    VARIANT = os.environ["VARIANT"]
    if VARIANT == "baseline":
        route_all_nets = router.route_all_nets
    else:
        route_all_nets = __import__(VARIANT).route_all_nets

# reuse the reading and counting code of the main run.py
# (it can't be a normal import: this file is also called run.py)
spec = importlib.util.spec_from_file_location("main_run", os.path.join(REPO, "run.py"))
main_run = importlib.util.module_from_spec(spec)
spec.loader.exec_module(main_run)

# keep every grid router.py makes (one per rip-up attempt), to count the searched points
grids = []
original_make_grid = router.make_grid


def make_grid_and_keep_it(width, height, via_cost, blocked_points, nets):
    grid = original_make_grid(width, height, via_cost, blocked_points, nets)
    grids.append(grid)
    return grid


router.make_grid = make_grid_and_keep_it


def route_command(file_name):
    width, height, via_cost, blocked_points, nets = main_run.read_input(file_name)

    start = time.perf_counter()
    routes, stats, error = route_all_nets(width, height, via_cost, blocked_points, nets)
    seconds = time.perf_counter() - start

    if error:
        print(error, file=sys.stderr)
        print("variant: %s | time: %.3f s" % (VARIANT, seconds), file=sys.stderr)
        sys.exit(1)

    # routes on stdout, in file order like the main run.py
    total_wl = 0
    total_vias = 0
    for net_name, pins in nets:
        print("NET " + net_name)
        for branch in routes[net_name]:
            print("BRANCH")
            for x, y, layer in branch:
                print(x, y, layer)
        print("END")
        wirelength, vias = main_run.count_wires_and_vias(routes[net_name])
        print("WL", wirelength, "VIAS", vias)
        total_wl += wirelength
        total_vias += vias

    # measurements on stderr, same format as the main run.py
    all_expanded = 0
    all_labelled = 0
    for grid in grids:
        for net_name, expanded, labelled in grid["searched_counts"]:
            all_expanded += expanded
            all_labelled += labelled

    print("variant:", VARIANT, file=sys.stderr)
    print("order:", " ".join(stats["order"]), "| rip-ups:", stats["rip_ups"], file=sys.stderr)
    print("total cost:", total_wl + via_cost * total_vias, "| WL:", total_wl,
          "| vias:", total_vias, "| via cost:", via_cost, file=sys.stderr)
    print("time: %.3f s" % seconds, file=sys.stderr)
    print("points searched in all attempts: expanded %d, labelled %d" % (all_expanded, all_labelled),
          file=sys.stderr)
    print("points searched per branch (grid has", width * height * 3, "points):", file=sys.stderr)
    branch_number = {}
    for net_name, expanded, labelled in stats["searched_counts"]:
        if net_name not in branch_number:
            branch_number[net_name] = 0
        branch_number[net_name] += 1
        print("  %s branch %d: expanded %d, labelled %d"
              % (net_name, branch_number[net_name], expanded, labelled), file=sys.stderr)


def draw_command(input_file, routes_file):
    width, height, via_cost, blocked_points, nets = main_run.read_input(input_file)
    routes = main_run.read_routes(routes_file)
    print(draw.make_svg(width, height, blocked_points, nets, routes))


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "route":
        route_command(sys.argv[2])
    elif len(sys.argv) == 4 and sys.argv[1] == "draw":
        draw_command(sys.argv[2], sys.argv[3])
    else:
        print("usage:", file=sys.stderr)
        print("  python run.py route FILE", file=sys.stderr)
        print("  python run.py draw FILE ROUTES", file=sys.stderr)
        sys.exit(2)
