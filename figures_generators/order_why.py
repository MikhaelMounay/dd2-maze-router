# Numbers for the "why order wins and loses" slide: for every input, the cost of each net
# with Lee (file order), shortest first and MST pin order, printed only where they differ.
# Also prints each variant's cost change against Lee, in percent, by input.
# Reads: experiments/gen_*.txt, tests/maze/visible/{multi,bus}.txt
#        experiments/results/{baseline,short_first,mst_pins}/*_routes.txt and *_stats.txt
import os
from common import REPO, RESULTS, generated_cases, read_stats   # first: adds the repo to the path
import run

cases = []
for name, width, height in generated_cases():
    cases.append((name, os.path.join(REPO, "experiments", name + ".txt")))
for name in ["multi", "bus"]:
    cases.append((name, os.path.join(REPO, "tests", "maze", "visible", name + ".txt")))

variants = ["baseline", "short_first", "mst_pins"]
for name, path in cases:
    width, height, via_cost, blocked_points, nets = run.read_input(path)
    stats = {}
    net_cost = {}
    for variant in variants:
        stats[variant] = read_stats(os.path.join(RESULTS, variant, name + "_stats.txt"))
        routes = run.read_routes(os.path.join(RESULTS, variant, name + "_routes.txt"))
        net_cost[variant] = {}
        for net_name, pins in nets:
            wl, vias = run.count_wires_and_vias(routes[net_name])
            net_cost[variant][net_name] = wl + via_cost * vias

    lee = stats["baseline"]["cost"]
    print("== %s: Lee %d, shortest first %d (%+.1f%%), MST %d (%+.1f%%)" % (
        name, lee, stats["short_first"]["cost"], 100.0 * (stats["short_first"]["cost"] - lee) / lee,
        stats["mst_pins"]["cost"], 100.0 * (stats["mst_pins"]["cost"] - lee) / lee))
    for variant in variants:
        order = stats[variant]["order"]
        print("   %-11s order %s" % (variant, " ".join(order)))
    for net_name, pins in nets:
        costs = [net_cost[variant][net_name] for variant in variants]
        if costs[0] != costs[1] or costs[0] != costs[2]:
            place = stats["short_first"]["order"].index(net_name) + 1
            print("   %-4s %d pins: Lee %3d | shortest first %3d (routed %d of %d) | MST %3d" % (
                net_name, len(pins), costs[0], costs[1], place, len(nets), costs[2]))
