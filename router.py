import heapq
import time


def route_all_nets(width, height, via_cost, blocked_points, nets):
    # for multi-net routing, we need to try different orders of routing the nets (rip up and reroute)
    order = []
    for net_name, pins in nets:
        order.append(net_name)

    # maximum run time 120 as specified
    start_time = time.time()

    tried_orders = []
    rip_ups = 0
    while time.time() - start_time <= 120:
        # fixed logical error: list(order) instead of order, without the list(), order was being modified in place, hence not actually saving the tried order
        tried_orders.append(list(order))

        # (re)route
        routes, failed_net, searched_counts = route_in_order(
            width, height, via_cost, blocked_points, nets, order
        )
        if failed_net is None:
            # just collecting stats for final reporting
            stats = {
                "order": order,
                "rip_ups": rip_ups,
                "searched_counts": searched_counts,
            }

            return routes, stats, None

        # rip-up
        # move the failed net to the front and try again
        rip_ups += 1
        order.remove(failed_net)
        order.insert(0, failed_net)

        # break circular loops of trying the same order again
        if order in tried_orders:
            break

    error = "could not route all nets, last failed net: " + failed_net

    return None, None, error


def route_in_order(width, height, via_cost, blocked_points, nets, order):
    # create the grid and initialize it with blocked points and pins
    # this grid will be used for routing all nets
    # updated after each net is routed to include the new branches as blocked points
    grid = make_grid(width, height, via_cost, blocked_points, nets)

    pins_of_net = {}
    for net_name, pins in nets:
        pins_of_net[net_name] = pins

    # route nets one by one, updating the grid after each net is routed
    routes = {}
    for net_name in order:
        branches = route_net(grid, net_name, pins_of_net[net_name])

        if branches is None:
            return None, net_name, grid["searched_counts"]

        # add net to grid in order to block the points used by this net for the next nets
        # Now checkpoint passed, currently adding support for multi-net routing
        save_net(grid, net_name, branches)

        routes[net_name] = branches

    return routes, None, grid["searched_counts"]


def make_grid(width, height, via_cost, blocked_points, nets):
    grid = {}
    grid["width"] = width
    grid["height"] = height
    grid["via_cost"] = via_cost
    grid["blocked_points"] = blocked_points
    # grid point: name of the net that uses it
    grid["used_by"] = {}
    # (x, y, cut): net name, cut 1 is M1-M2 and cut 2 is M2-M3
    grid["via_used_by"] = {}
    # pin point: name of its net
    grid["pin_of"] = {}
    # how many points each search labelled
    grid["searched_counts"] = []

    for net_name, pins in nets:
        for pin in pins:
            grid["pin_of"][pin] = net_name

    return grid


def route_net(grid, net_name, pins):
    # tree starts as the first pin, then every later pin joins with one branch
    tree = set()
    tree.add(pins[0])

    connected_pins = [pins[0]]

    branches = []
    for target in pins[1:]:
        # a branch may not pass through a pin of this net that is not connected yet
        pins_to_avoid = set()
        for pin in pins:
            if pin not in connected_pins and pin != target:
                pins_to_avoid.add(pin)

        grid_points = lees_algorithm(grid, net_name, tree, target, pins_to_avoid)
        if grid_points is None:
            return None

        branch = trace_back(grid, grid_points, target, net_name, pins_to_avoid)
        branches.append(branch)
        for point in branch:
            tree.add(point)
        connected_pins.append(target)

    return branches


def lees_algorithm(grid, net_name, tree, target, pins_to_avoid):
    # cost_at[point] = cheapest cost to reach that point from the tree (0 on the tree)
    cost_at = {}
    queue = []
    for point in tree:
        cost_at[point] = 0
        heapq.heappush(queue, (0, point))

    finished = set()
    while len(queue) > 0:
        cost, point = heapq.heappop(queue)
        if point in finished:
            continue
        finished.add(point)

        if point == target:
            break

        for next_point, step_cost in available_moves(
            grid, point, net_name, pins_to_avoid
        ):
            new_cost = cost + step_cost
            if next_point not in cost_at or new_cost < cost_at[next_point]:
                cost_at[next_point] = new_cost
                heapq.heappush(queue, (new_cost, next_point))

    grid["searched_counts"].append((net_name, len(finished), len(cost_at)))

    if target not in finished:
        return None

    return cost_at


def available_moves(grid, point, net_name, pins_to_avoid):
    x, y, layer = point

    moves = []
    _directions = [(0, 1, 0), (1, 0, 0), (0, -1, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)]
    _is_horizontal = {1: True, 2: False, 3: True}

    for dx, dy, dlayer in _directions:
        next_point = (x + dx, y + dy, layer + dlayer)
        if not is_valid_move(grid, next_point, net_name, pins_to_avoid):
            continue

        if dlayer == 0:
            # a wire step, must follow the layer's direction
            moving_horizontally = dx != 0
            if moving_horizontally != _is_horizontal[layer]:
                continue

            # a wire step, cost is 1
            moves.append((next_point, 1))
        else:
            # a via
            cut = min(layer, layer + dlayer)
            if not is_valid_via(grid, x, y, cut, net_name):
                continue

            # a via step, cost is via_cost
            moves.append((next_point, grid["via_cost"]))

    return moves


def is_valid_move(grid, point, net_name, pins_to_avoid):
    x, y, layer = point

    if x < 0 or x >= grid["width"]:
        return False
    if y < 0 or y >= grid["height"]:
        return False
    if layer < 1 or layer > 3:
        return False
    if point in grid["blocked_points"]:
        return False
    if point in pins_to_avoid:
        return False

    # the point must not belong to another net
    if point in grid["used_by"] and grid["used_by"][point] != net_name:
        return False

    # no other net's pin, even if that net is not routed yet
    if point in grid["pin_of"] and grid["pin_of"][point] != net_name:
        return False

    return True


def is_valid_via(grid, x, y, cut, net_name):
    # just for reporting: trying turning off DR3
    # return True

    # no via of another net to be a neighbor of this via
    _neighbor_directions = [-1, 0, 1]

    for dx in _neighbor_directions:
        for dy in _neighbor_directions:
            neighbour = (x + dx, y + dy, cut)

            if neighbour in grid["via_used_by"]:
                if grid["via_used_by"][neighbour] != net_name:
                    return False

    return True


def trace_back(grid, cost_at, target, net_name, pins_to_avoid):
    path = [target]
    current = target

    while cost_at[current] != 0:
        found = False

        for next_point, step_cost in available_moves(
            grid, current, net_name, pins_to_avoid
        ):
            if (
                next_point in cost_at
                and cost_at[next_point] + step_cost == cost_at[current]
            ):
                current = next_point
                found = True
                break

        if not found:
            raise RuntimeError("trace-back got stuck at " + str(current))

        path.append(current)

    path.reverse()

    return path


def save_net(grid, net_name, branches):
    for branch in branches:
        for i in range(len(branch)):
            x, y, layer = branch[i]
            grid["used_by"][branch[i]] = net_name

            if i > 0:
                previous_layer = branch[i - 1][2]

                if previous_layer != layer:
                    cut = min(layer, previous_layer)

                    grid["via_used_by"][(x, y, cut)] = net_name
