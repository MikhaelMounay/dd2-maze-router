"""SVG visualization for the maze router.

Usage from run.py:
    svg_text = draw.make_svg(width, height, blocked_points, nets, routes)

Draws one panel per layer (M1, M2, M3) side by side, with the grid and that
layer's blocks, every net's wires in its own colour, every via on both layers
it joins, all pins with their net names, and a legend with each net's pin
count, WL and via count.
"""

CELL = 30          # size of one grid cell in pixels
MARGIN = 40        # space around and between the panels
TITLE_SPACE = 30   # space above each panel for its title
LINE_HEIGHT = 22   # height of one legend line

COLOURS = [
    "#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4", "#42d4f4",
    "#f032e6", "#9a6324", "#469990", "#808000", "#000075", "#bfef45",
]
LAYER_TITLES = {1: "M1 (east-west)", 2: "M2 (north-south)", 3: "M3 (east-west)"}

BLOCK_FILL = "#999999"
GRID_STROKE = "#dddddd"


def make_svg(width, height, blocked_points, nets, routes):
    """Return the whole picture as SVG text.

    nets   -- list of (net name, list of pins) in file order
    routes -- dict: net name -> list of branches, each a list of (x, y, layer)
    """
    panel_width = width * CELL
    panel_height = height * CELL
    panel_top = MARGIN + TITLE_SPACE

    svg_width = 4 * MARGIN + 3 * panel_width
    legend_top = panel_top + panel_height + MARGIN
    svg_height = legend_top + (len(nets) + 1) * LINE_HEIGHT + MARGIN

    def panel_left(layer):
        return MARGIN + (layer - 1) * (panel_width + MARGIN)

    def to_pixel(x, y, layer):
        # y grows to the north on the grid but downwards in SVG, so flip it
        px = panel_left(layer) + x * CELL + CELL // 2
        py = panel_top + (height - 1 - y) * CELL + CELL // 2
        return px, py

    colour_of = {}
    for i, (net_name, _pins) in enumerate(nets):
        colour_of[net_name] = COLOURS[i % len(COLOURS)]

    out = []
    out.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{svg_width}" height="{svg_height}" '
        f'viewBox="0 0 {svg_width} {svg_height}" font-family="Arial">'
    )
    out.append('<rect width="100%" height="100%" fill="white"/>')

    # panels: title and grid lines
    for layer in (1, 2, 3):
        left = panel_left(layer)
        out.append(
            f'<text x="{left}" y="{panel_top - 10}" font-size="16" '
            f'font-weight="bold">{LAYER_TITLES[layer]}</text>'
        )
        for i in range(width + 1):
            x = left + i * CELL
            out.append(f'<line x1="{x}" y1="{panel_top}" x2="{x}" '
                       f'y2="{panel_top + panel_height}" stroke="{GRID_STROKE}"/>')
        for j in range(height + 1):
            y = panel_top + j * CELL
            out.append(f'<line x1="{left}" y1="{y}" x2="{left + panel_width}" '
                       f'y2="{y}" stroke="{GRID_STROKE}"/>')

    # blocks
    for x, y, layer in sorted(blocked_points):
        px, py = to_pixel(x, y, layer)
        out.append(f'<rect x="{px - CELL // 2}" y="{py - CELL // 2}" width="{CELL}" '
                   f'height="{CELL}" fill="{BLOCK_FILL}"/>')

    # wires (collect the vias on the way, they are drawn after the pins)
    vias = []
    for net_name, _pins in nets:
        colour = colour_of[net_name]
        for branch in routes.get(net_name, []):
            for (x1, y1, l1), (x2, y2, l2) in zip(branch, branch[1:]):
                if l1 != l2:
                    vias.append((x1, y1, l1, l2, colour))
                    continue
                px1, py1 = to_pixel(x1, y1, l1)
                px2, py2 = to_pixel(x2, y2, l2)
                out.append(f'<line x1="{px1}" y1="{py1}" x2="{px2}" y2="{py2}" '
                           f'stroke="{colour}" stroke-width="5" stroke-linecap="round"/>')

    # pins, with the net name next to each one (pins are all on M1)
    for net_name, pins in nets:
        for x, y, layer in pins:
            px, py = to_pixel(x, y, layer)
            out.append(f'<circle cx="{px}" cy="{py}" r="8" fill="{colour_of[net_name]}" '
                       f'stroke="black" stroke-width="2"/>')
            out.append(f'<text x="{px + 9}" y="{py - 9}" font-size="11">{net_name}</text>')

    # vias on both layers they join, on top of the pins so they stay visible
    for x, y, l1, l2, colour in vias:
        for layer in (l1, l2):
            px, py = to_pixel(x, y, layer)
            out.append(f'<rect x="{px - 6}" y="{py - 6}" width="12" height="12" '
                       f'fill="{colour}" stroke="black" stroke-width="2"/>')

    # legend: symbols, then one line per net
    x, y = MARGIN, legend_top
    out.append(f'<circle cx="{x + 8}" cy="{y}" r="8" fill="white" stroke="black" stroke-width="2"/>')
    out.append(f'<text x="{x + 22}" y="{y + 5}" font-size="13">pin</text>')
    out.append(f'<rect x="{x + 72}" y="{y - 6}" width="12" height="12" fill="white" '
               f'stroke="black" stroke-width="2"/>')
    out.append(f'<text x="{x + 90}" y="{y + 5}" font-size="13">via</text>')
    out.append(f'<rect x="{x + 140}" y="{y - 8}" width="16" height="16" fill="{BLOCK_FILL}"/>')
    out.append(f'<text x="{x + 162}" y="{y + 5}" font-size="13">block</text>')

    for net_name, pins in nets:
        wirelength = via_count = 0
        for branch in routes.get(net_name, []):
            for a, b in zip(branch, branch[1:]):
                if a[2] != b[2]:
                    via_count += 1
                else:
                    wirelength += 1
        y += LINE_HEIGHT
        out.append(f'<line x1="{x}" y1="{y}" x2="{x + 20}" y2="{y}" '
                   f'stroke="{colour_of[net_name]}" stroke-width="5"/>')
        out.append(f'<text x="{x + 30}" y="{y + 5}" font-size="13">{net_name}: '
                   f'{len(pins)} pins, WL {wirelength}, {via_count} vias</text>')

    out.append("</svg>")
    return "\n".join(out)
