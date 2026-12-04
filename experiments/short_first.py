# Variant 2: start with the shortest nets first instead of the file order.
# A net's length is estimated by the half perimeter of its pins' bounding box.
import router


def half_perimeter(pins):
    xs = [pin[0] for pin in pins]
    ys = [pin[1] for pin in pins]
    return (max(xs) - min(xs)) + (max(ys) - min(ys))


def route_all_nets(width, height, via_cost, blocked_points, nets):
    # router.py starts from the order of the nets list, so just sort the list
    # (sorted() is stable: nets with the same length keep their file order)
    nets_by_length = sorted(nets, key=lambda net: half_perimeter(net[1]))
    return router.route_all_nets(width, height, via_cost, blocked_points, nets_by_length)
