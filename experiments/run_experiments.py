# Runs every variant on the course tests and on the generated tests, and saves everything.
#   python run_experiments.py
# Results go to results/<variant>/:
#   grade_public.txt      grade.py on the course tests (../tests)
#   grade_generated.txt   grade.py on the generated tests (legality and total cost)
#   <case>_routes.txt     run.py's routes for every case
#   <case>_stats.txt      run.py's measurements for every case
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(HERE, "..")
GRADE = os.path.join(REPO, "grade.py")

VARIANTS = ["baseline", "astar", "short_first", "mst_pins"]   # add "baseline" to run the main router too

# name, width, height, nets, seed (via cost 2); about one net per 35 grid points
GENERATED = [
    ("gen_10x8", 10, 8, 2, 1),
    ("gen_16x12", 16, 12, 5, 1),
    ("gen_20x14", 20, 14, 8, 1),
    ("gen_26x18", 26, 18, 13, 1),
    ("gen_32x24", 32, 24, 21, 2),
    ("gen_40x30", 40, 30, 34, 1),
]
PUBLIC = ["open", "block", "tree", "multi", "bus"]


def run(command, variant):
    env = dict(os.environ)
    env["VARIANT"] = variant
    return subprocess.run(command, cwd=HERE, env=env, capture_output=True, text=True)


def make_generated_tests():
    # the input files, only if they are missing
    for name, width, height, nets, seed in GENERATED:
        path = os.path.join(HERE, name + ".txt")
        if not os.path.isfile(path):
            print("generating", name)
            subprocess.run([sys.executable, "generate.py", str(width), str(height), str(nets),
                            str(seed), "2", path], cwd=HERE, check=True)

    # a small test folder in grade.py's format, so grade.py can check the generated cases too.
    # there is no reference cost for them, so it is set very high: grade.py then only
    # checks that the routes are legal and prints their total cost
    folder = os.path.join(HERE, "generated_tests")
    os.makedirs(os.path.join(folder, "maze", "expected"), exist_ok=True)
    cases = []
    for name, width, height, nets, seed in GENERATED:
        with open(os.path.join(folder, "maze", "expected", name + ".json"), "w") as file:
            json.dump({"ref_cost": 1000000}, file)
        cases.append({"id": name, "input": "../../" + name + ".txt", "hidden": False,
                      "check": "route_bound", "expected": "expected/" + name + ".json"})
    with open(os.path.join(folder, "manifest.json"), "w") as file:
        json.dump({"maze": {"core": [], "full": cases}}, file, indent=1)
    return folder


def main():
    generated_tests = make_generated_tests()

    for variant in VARIANTS:
        print("== variant:", variant)
        out_dir = os.path.join(HERE, "results", variant)
        os.makedirs(out_dir, exist_ok=True)

        # grade.py on the course tests and on the generated ones
        p = run([sys.executable, GRADE, "maze", "--sub", HERE, "--tests", os.path.join(REPO, "tests")], variant)
        with open(os.path.join(out_dir, "grade_public.txt"), "w") as file:
            file.write(p.stdout + p.stderr)
        p = run([sys.executable, GRADE, "maze", "--sub", HERE, "--tests", generated_tests, "--only", "full"], variant)
        with open(os.path.join(out_dir, "grade_generated.txt"), "w") as file:
            file.write(p.stdout + p.stderr)

        # run.py on every case, to keep the routes and the measurements
        inputs = []
        for case in PUBLIC:
            inputs.append((case, os.path.join(REPO, "tests", "maze", "visible", case + ".txt")))
        for name, width, height, nets, seed in GENERATED:
            inputs.append((name, os.path.join(HERE, name + ".txt")))

        for case, path in inputs:
            p = run([sys.executable, "run.py", "route", path], variant)
            with open(os.path.join(out_dir, case + "_routes.txt"), "w") as file:
                file.write(p.stdout)
            with open(os.path.join(out_dir, case + "_stats.txt"), "w") as file:
                file.write(p.stderr)
            status = "ok" if p.returncode == 0 else "FAILED"
            print("  %-10s %s" % (case, status))

    print("done, see results/")


if __name__ == "__main__":
    main()
