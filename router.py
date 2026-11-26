def route_all_nets(width, height, via_cost, blocked_points, nets):
    # create the grid and initialize it with blocked points and pins
    # this grid will be used for routing all nets
    # updated after each net is routed to include the new branches as blocked points
    grid = make_grid(width, height, via_cost, blocked_points, nets)

    # TODO: route nets one by one, updating the grid after each net is routed
    routes = {}
    for net_name, pins in nets:
            branches = route_net(grid, net_name, pins)
    
            if branches is None:
                error = "could not route net " + net_name
                return routes, error
            
            # TODO: should add net to grid in order to block the points used by this net for the next nets
            # left for later as I'm testing on a single net for now
    
            routes[net_name] = branches
    
    return routes, None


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
    grid["labelled_counts"] = []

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

        # TODO: implement Lee's algorithm to find the shortest path from the tree to the target pin, avoiding blocked points and pins_to_avoid
        grid_points = lees_algorithm(grid, net_name, tree, target, pins_to_avoid)
        if grid_points is None:
            return None

        # TODO: trace back the path from the target to the tree and add it to the branches

    return branches

def lees_algorithm(grid, net_name, tree, target, pins_to_avoid):
    # TODO: implement Lee's algorithm to find the shortest path from the tree to the target pin, avoiding blocked points and pins_to_avoid
    return None

