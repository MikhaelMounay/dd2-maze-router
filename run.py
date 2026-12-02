import sys
from router import route_all_nets
from draw import make_svg


def read_input(file_name):
    width = 0
    height = 0
    via_cost = 1
    blocked_points = set()
    nets = []  # list of (net name, list of pins)

    with open(file_name) as file:
        for line in file:
            # drop comments
            line = line.split("#")[0]

            words = line.split()
            if len(words) == 0:
                continue

            if words[0] == ".grid":
                width = int(words[1])
                height = int(words[2])

            elif words[0] == ".via_cost":
                via_cost = int(words[1])

            elif words[0] == ".block":
                if words[1] == "*":
                    layers = [1, 2, 3]
                else:
                    layers = [int(words[1])]
                x1, y1, x2, y2 = (
                    int(words[2]),
                    int(words[3]),
                    int(words[4]),
                    int(words[5]),
                )
                for layer in layers:
                    for x in range(min(x1, x2), max(x1, x2) + 1):
                        for y in range(min(y1, y2), max(y1, y2) + 1):
                            blocked_points.add((x, y, layer))

            elif words[0] == ".net":
                net_name = words[1]
                numbers = [int(w) for w in words[2:]]
                pins = []
                for i in range(0, len(numbers), 2):
                    pins.append(
                        (numbers[i], numbers[i + 1], 1)
                    )  # hardcoded: every pin is on M1
                nets.append((net_name, pins))

    return width, height, via_cost, blocked_points, nets


def route_command(file_name):
    # input parsing
    width, height, via_cost, blocked_points, nets = read_input(file_name)

    # do the routing
    routes, stats, error = route_all_nets(width, height, via_cost, blocked_points, nets)
    if error:
        print(error, file=sys.stderr)
        sys.exit(1)

    # print stats used for reporting (out of the specified output format; printed to stderr so it doesn't make the grade.py tests to fail)
    total_wl = 0
    total_vias = 0
    for net_name, _pins in nets:
        wl, vias = count_wires_and_vias(routes[net_name])
        total_wl += wl
        total_vias += vias

    print(
        "order:",
        " ".join(stats["order"]),
        "| rip-ups:",
        stats["rip_ups"],
        file=sys.stderr,
    )
    print(
        "total cost:",
        total_wl + via_cost * total_vias,
        "| WL:",
        total_wl,
        "| vias:",
        total_vias,
        "| via cost:",
        via_cost,
        file=sys.stderr,
    )

    print(
        "points searched per branch (grid has",
        width * height * 3,
        "points):",
        file=sys.stderr,
    )
    branch_number = {}
    for net_name, expanded, labelled in stats["searched_counts"]:
        if net_name not in branch_number:
            branch_number[net_name] = 0
        branch_number[net_name] += 1
        print(
            "  %s branch %d: expanded %d, labelled %d"
            % (net_name, branch_number[net_name], expanded, labelled),
            file=sys.stderr,
        )

    # print the results in the format specified
    for net_name, _pins in nets:
        branches = routes[net_name]

        print("NET " + net_name)

        for branch in branches:
            print("BRANCH")
            for x, y, layer in branch:
                print(x, y, layer)

        print("END")

        wirelength, vias = count_wires_and_vias(branches)
        print("WL", wirelength, "VIAS", vias)


def count_wires_and_vias(branches):
    wirelength = 0
    vias = 0

    for branch in branches:
        for i in range(1, len(branch)):
            if branch[i][2] != branch[i - 1][2]:
                vias += 1
            else:
                wirelength += 1

    return wirelength, vias


def draw_command(input_file, routes_file):
    width, height, via_cost, blocked_points, nets = read_input(input_file)
    routes = read_routes(routes_file)
    print(make_svg(width, height, blocked_points, nets, routes))


def read_routes(file_name):
    # reads a file in the route output format: net name -> list of branches
    routes = {}
    with open(file_name, encoding="utf-8-sig") as file:
        for line in file:
            words = line.split()
            if len(words) == 0:
                continue

            if words[0] == "NET":
                net_name = words[1]
                routes[net_name] = []
            elif words[0] == "BRANCH":
                routes[net_name].append([])
            elif words[0] == "END" or words[0] == "WL":
                continue
            else:
                x, y, layer = int(words[0]), int(words[1]), int(words[2])
                routes[net_name][-1].append((x, y, layer))

    return routes


def main():
    # CLI arguments
    # route
    if len(sys.argv) == 3 and sys.argv[1] == "route":
        route_command(sys.argv[2])
    # draw
    elif len(sys.argv) == 4 and sys.argv[1] == "draw":
        draw_command(sys.argv[2], sys.argv[3])
    # invalid usage
    else:
        print("usage:", file=sys.stderr)
        print("  python run.py route FILE", file=sys.stderr)
        print("  python run.py draw FILE ROUTES", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
