# Makes every figure used in the slides. Run from anywhere:
#   python figures_generators/make_all.py
# Needs matplotlib (pip install matplotlib). Nothing here is random, so a rerun gives the same figures.
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = ["draw_route_pictures.py", "plot_tree_branches.py", "plot_expanded_vs_size.py",
           "plot_time_vs_size.py", "plot_bus_branches.py", "plot_dr3_detour.py",
           "via_cost_split.py", "table_lee_vs_astar.py", "order_why.py"]

for script in SCRIPTS:
    print("==", script)
    subprocess.run([sys.executable, os.path.join(HERE, script)], cwd=HERE, check=True)
