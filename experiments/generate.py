# Random input files for the larger experiments (the handout asks for inputs we generate).
#   python generate.py W H NETS SEED VIA_COST OUTPUT_FILE
import random
import sys


def main():
    if len(sys.argv) != 7:
        print("usage: python generate.py W H NETS SEED VIA_COST OUTPUT_FILE", file=sys.stderr)
        sys.exit(2)
    width, height, net_count, seed = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    via_cost = int(sys.argv[5])

    rng = random.Random(seed)
    lines = []
    lines.append("# generated: %d x %d, %d nets, seed %d" % (width, height, net_count, seed))
    lines.append(".grid %d %d" % (width, height))
    lines.append(".via_cost %d" % via_cost)

    # a few small blocks
    used = set()
    for i in range(max(1, width * height // 80)):
        layer = rng.choice(["1", "2", "3", "*"])
        x1 = rng.randrange(width - 1)
        y1 = rng.randrange(height - 1)
        x2 = x1 + rng.randrange(2)
        y2 = y1 + rng.randrange(2)
        lines.append(".block %s %d %d %d %d" % (layer, x1, y1, x2, y2))
        if layer == "1" or layer == "*":
            for x in range(x1, x2 + 1):
                for y in range(y1, y2 + 1):
                    used.add((x, y))   # no pins inside an M1 block

    # pins: the first one anywhere, the others near it, so most nets are local
    reach = max(3, min(width, height) // 3)
    for i in range(net_count):
        pin_count = rng.choice([2, 2, 3, 4])
        pins = []
        tries = 0
        while len(pins) < pin_count and tries < 1000:
            tries += 1
            if len(pins) == 0:
                x = rng.randrange(width)
                y = rng.randrange(height)
            else:
                x = pins[0][0] + rng.randint(-reach, reach)
                y = pins[0][1] + rng.randint(-reach, reach)
            if x < 0 or x >= width or y < 0 or y >= height or (x, y) in used:
                continue
            used.add((x, y))
            pins.append((x, y))
        if len(pins) >= 2:
            lines.append(".net N%d %s" % (i + 1, " ".join("%d %d" % (x, y) for x, y in pins)))

    # written by Python itself, so PowerShell can't change the encoding
    with open(sys.argv[6], "w") as file:
        file.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
