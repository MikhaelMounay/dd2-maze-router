# Numbers for the "Lee and A* as the grid grows" slide: quality, run time and search effort
# of Lee and A* on every generated grid. Prints a table, writes no file.
# Reads: experiments/gen_*.txt (for the grid size and net count)
#        experiments/results/{baseline,astar}/gen_*_stats.txt
import os
from common import REPO, RESULTS, generated_cases, read_stats

print("grid    | points | nets | rip-ups | cost Lee | cost A* | time Lee | time A* | expanded Lee | expanded A* | ratio")
total_lee = 0
total_astar = 0
totals = {"points": 0, "nets": 0, "rip_ups": 0, "cost": 0, "time_lee": 0.0, "time_astar": 0.0}
for name, width, height in generated_cases():
    lee = read_stats(os.path.join(RESULTS, "baseline", name + "_stats.txt"))
    astar = read_stats(os.path.join(RESULTS, "astar", name + "_stats.txt"))
    if lee["cost"] != astar["cost"] or lee["order"] != astar["order"]:
        raise SystemExit(name + ": Lee and A* do not agree, check the results")

    nets = 0
    with open(os.path.join(REPO, "experiments", name + ".txt")) as file:
        for line in file:
            if line.startswith(".net"):
                nets += 1

    totals["points"] += 3 * width * height
    totals["nets"] += nets
    totals["rip_ups"] += lee["rip_ups"]
    totals["cost"] += lee["cost"]
    totals["time_lee"] += lee["time"]
    totals["time_astar"] += astar["time"]
    total_lee += lee["all_expanded"]
    total_astar += astar["all_expanded"]
    print("%-7s | %6d | %4d | %7d | %8d | %7d | %7.3fs | %6.3fs | %12d | %11d | %4.1fx" % (
        "%dx%d" % (width, height), 3 * width * height, nets, lee["rip_ups"], lee["cost"], astar["cost"],
        lee["time"], astar["time"], lee["all_expanded"], astar["all_expanded"],
        lee["all_expanded"] / astar["all_expanded"]))

print("%-7s | %6d | %4d | %7d | %8d | %7d | %7.3fs | %6.3fs | %12d | %11d | %4.1fx" % (
    "total", totals["points"], totals["nets"], totals["rip_ups"], totals["cost"], totals["cost"],
    totals["time_lee"], totals["time_astar"], total_lee, total_astar, total_lee / total_astar))
