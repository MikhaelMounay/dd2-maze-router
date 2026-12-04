# Numbers for report item 2: splits the change from via cost 2 to via cost 1 on bus.txt into
# the effect of the price and the effect of the net order. Prints a table, writes no file.
# Reads: tests/maze/visible/bus.txt; uses router.py's route_in_order on a fresh grid each time
import os
from common import REPO   # first: adds the repo to the path
import router
import run

width, height, via_cost, blocked_points, nets = run.read_input(os.path.join(REPO, "tests", "maze", "visible", "bus.txt"))
file_order = [name for name, pins in nets]
n7_first = ["N7"] + [name for name in file_order if name != "N7"]

print("via cost | order      | WL  | vias | total")
for cost in [1, 2]:
    for label, order in [("file order", file_order), ("N7 first", n7_first)]:
        routes, failed_net, counts = router.route_in_order(width, height, cost, blocked_points, nets, order)
        if failed_net is not None:
            print("%8d | %-10s | fails at %s" % (cost, label, failed_net))
            continue
        wl = vias = 0
        for name in routes:
            a, b = run.count_wires_and_vias(routes[name])
            wl += a
            vias += b
        print("%8d | %-10s | %3d | %4d | %5d" % (cost, label, wl, vias, wl + cost * vias))
