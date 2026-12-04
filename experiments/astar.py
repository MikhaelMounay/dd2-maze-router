# Variant 1: A* search instead of Lee's search.
# Only the search changes. Everything else (moves, design rules, trace-back, tree building,
# rip-up) is router.py's own code.
import heapq

import router


def estimate(point, target, via_cost):
    # lower bound on the cost still needed to reach the target (a pin, so on M1)
    x, y, layer = point
    tx, ty, tlayer = target
    distance = abs(tx - x) + abs(ty - y)

    if layer == 1:
        if ty != y:
            vias = 2   # M1 can't move north-south: up to M2 and back down
        else:
            vias = 0
    else:
        vias = layer - 1   # from M2 or M3 we must at least come back down to M1

    return distance + vias * via_cost


def a_star_search(grid, net_name, tree, target, pins_to_avoid):
    # same as router.lees_algorithm, but the queue is ordered by cost + estimate,
    # so the search heads toward the target instead of growing in every direction
    cost_at = {}
    queue = []
    for point in tree:
        cost_at[point] = 0
        heapq.heappush(queue, (estimate(point, target, grid["via_cost"]), 0, point))

    finished = set()
    while len(queue) > 0:
        guess, cost, point = heapq.heappop(queue)
        if point in finished:
            continue
        finished.add(point)

        if point == target:
            break

        for next_point, step_cost in router.available_moves(grid, point, net_name, pins_to_avoid):
            new_cost = cost + step_cost
            if next_point not in cost_at or new_cost < cost_at[next_point]:
                cost_at[next_point] = new_cost
                new_guess = new_cost + estimate(next_point, target, grid["via_cost"])
                heapq.heappush(queue, (new_guess, new_cost, next_point))

    grid["searched_counts"].append((net_name, len(finished), len(cost_at)))

    if target not in finished:
        return None

    return cost_at


def route_all_nets(width, height, via_cost, blocked_points, nets):
    # swap the search inside router.py, then route exactly like the main router
    router.lees_algorithm = a_star_search
    return router.route_all_nets(width, height, via_cost, blocked_points, nets)
