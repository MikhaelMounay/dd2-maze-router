# AI Use Disclosure

**Course:** CSCE 3304 - Digital Design II (Fall 2026, AUC)  
**Project:** Project 2, Option 4 - 3-Layer Lee Maze Router  
**Author:** Mikhael Khalil

This file documents all uses of AI tools during the development of this repository, including the date, tool used, what was asked, and what was kept.

---

## AI Assistance Log

| Date | Tool | Files | What Was Asked | What Was Kept |
| :--- | :--- | :--- | :--- | :--- |
| 2026-11-25 – 2026-11-26 | Claude | `run.py` | Assistance with parsing the input file directives (`.grid`, `.via_cost`, `.block`, `.net`) in `read_input()` and formatting the routed output (`NET`, `BRANCH`, `END`, `WL ... VIAS ...`) in `route_command()`. | Adapted portions of the input parsing in `read_input()` and output formatting in `route_command()`; verified against the `grade.py` core tests (3/3 passing). |
| 2026-12-02 | Claude | `draw.py`, `run.py` | Help writing the SVG visualization module (`draw.py`) to draw three side-by-side metal layers (M1, M2, M3) with grid lines, blockages, colored wires, pins, vias, and a legend, along with `read_routes()` and `draw_command()` in `run.py`. | Kept `draw.py` (`make_svg()`) and `read_routes()` / `draw_command()` in `run.py`; tested and verified with `grade.py`. |
| 2026-12-02 | Claude | `run.py` | Help diagnosing `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0: invalid start byte` raised in `read_routes()` when running `py run.py draw tests\maze\visible\bus.txt bus_routes.txt`. | Identified that Windows PowerShell's `>` redirection writes UTF-16 LE with BOM (`0xFF 0xFE`). Kept `encoding="utf-8-sig"` in `read_routes()` and ensured generated route files are saved in UTF-8 encoding. |
| 2026-12-02 | Claude | `run.py` | Help writing the reporting statistics printout inside `route_command()` (net order, rip-up count, total cost, wirelength, via count, and per-branch expanded/labelled point counts) without breaking `grade.py`. | Kept the statistics printing block in `route_command()` writing to `sys.stderr` so `stdout` remains strictly compliant with the required route output format. |
| 2026-12-04 | Claude | `experiments/` | Help creating a synthetic test-case generator (`generate.py`), implementing three single-change router variants (`astar.py`, `short_first.py`, `mst_pins.py`), and writing an experiment runner (`run.py`, `run_experiments.py`) to benchmark them against the baseline router. | Kept `experiments/generate.py`, the 6 generated grids (`gen_10x8.txt`–`gen_40x30.txt`), the three variant implementations (`astar.py`, `short_first.py`, `mst_pins.py`), `experiments/run.py`, `experiments/run_experiments.py`, `experiments/README.md`, and the collected results in `experiments/results/`. |
| 2026-12-04 – 2026-12-05 | Claude | Figure generator scripts, `slides.pdf`, `presentation.pdf` | Help creating figure generator scripts to produce charts/figures for `slides.pdf` and `presentation.pdf`, as well as assistance with writing and formatting both files. | Kept the figure generator scripts, the generated figures, and the written and formatted `slides.pdf` and `presentation.pdf`. |

---

## Notes on Core Implementation & Verification

- The core maze router in `router.py` (grid representation, Lee's wave-expansion algorithm, layer direction constraints, DR3 via spacing, traceback, and multi-net rip-up-and-reroute) was written and verified by the author, with AI assistance limited to the items listed above.
- All AI-assisted code was reviewed, tested, and verified against `grade.py` and the visible/generated test cases before being committed.
