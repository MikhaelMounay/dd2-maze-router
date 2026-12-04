# The route pictures in the slides: run.py's draw output for multi.txt and bus.txt.
# Reads: tests/maze/visible/multi.txt and bus.txt, output/multi_routes.txt and output/bus_routes.txt
# Writes: figures/multi_route.svg and figures/bus_route.svg (the same SVG that run.py draw prints)
import os
from common import FIGURES, REPO   # first: it adds the repo folder to the import path
import draw
import run

os.makedirs(FIGURES, exist_ok=True)
for case in ["multi", "bus"]:
    width, height, via_cost, blocked_points, nets = run.read_input(os.path.join(REPO, "tests", "maze", "visible", case + ".txt"))
    routes = run.read_routes(os.path.join(REPO, "output", case + "_routes.txt"))
    path = os.path.join(FIGURES, case + "_route.svg")
    with open(path, "w", encoding="utf-8") as file:
        file.write(draw.make_svg(width, height, blocked_points, nets, routes) + "\n")
    print("wrote", os.path.relpath(path, REPO))
