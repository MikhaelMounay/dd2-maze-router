import sys
from router import route_all_nets

def read_input(file_name):
    width = 0
    height = 0
    via_cost = 1
    blocked_points = set()
    nets = []   # list of (net name, list of pins)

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
                x1, y1, x2, y2 = int(words[2]), int(words[3]), int(words[4]), int(words[5])
                for layer in layers:
                    for x in range(min(x1, x2), max(x1, x2) + 1):
                        for y in range(min(y1, y2), max(y1, y2) + 1):
                            blocked_points.add((x, y, layer))

            elif words[0] == ".net":
                net_name = words[1]
                numbers = [int(w) for w in words[2:]]
                pins = []
                for i in range(0, len(numbers), 2):
                    pins.append((numbers[i], numbers[i + 1], 1))    # hardcoded: every pin is on M1
                nets.append((net_name, pins))

    return width, height, via_cost, blocked_points, nets


def route_command(file_name):
    # not implemented yet
    # just printing to test input parsing
    width, height, via_cost, blocked_points, nets = read_input(file_name)
    print("Routing nets from", file_name)
    print("Grid size:", width, "x", height)
    print("Via cost:", via_cost)
    print("Blocked points:", len(blocked_points))
    print("Nets to route:", len(nets))

    width, height, via_cost, blocked_points, nets = read_input(file_name)

    routes, error = route_all_nets(width, height, via_cost, blocked_points, nets)
    if error:
        print(error, file=sys.stderr)
        sys.exit(1)
    
    # TODO: print the routes with specified format
    print(routes)


def main():
    # CLI arguments
    # route
    if len(sys.argv) == 3 and sys.argv[1] == "route":
        route_command(sys.argv[2])
    # draw
    elif len(sys.argv) == 4 and sys.argv[1] == "draw":
        # not implemented yet, but we will call draw_command() with the two arguments
        # sys.argv[2], sys.argv[3]
        print("draw command not implemented yet")
    # invalid usage
    else:
        print("usage:", file=sys.stderr)
        print("  python run.py route FILE", file=sys.stderr)
        print("  python run.py draw FILE ROUTES", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
