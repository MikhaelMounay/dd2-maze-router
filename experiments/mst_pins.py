# Variant 3: connect each net's pins in minimum-spanning-tree order (Prim's algorithm)
# instead of the file order. The first pin stays first; then the next pin is always
# the unconnected one closest to a pin that is already connected.
import router


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def prim_order(pins):
    ordered = [pins[0]]
    left = list(pins[1:])

    while len(left) > 0:
        best_pin = None
        best_distance = None
        for pin in left:
            for connected in ordered:
                distance = manhattan(pin, connected)
                if best_pin is None or distance < best_distance:
                    best_pin = pin
                    best_distance = distance
        ordered.append(best_pin)
        left.remove(best_pin)

    return ordered


def route_all_nets(width, height, via_cost, blocked_points, nets):
    # router.py connects the pins in list order, so just reorder each net's pins
    nets_in_mst_order = []
    for net_name, pins in nets:
        nets_in_mst_order.append((net_name, prim_order(pins)))
    return router.route_all_nets(width, height, via_cost, blocked_points, nets_in_mst_order)
