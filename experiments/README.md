# Experiments

Three alternatives to the main router. Each file changes one thing and reuses `router.py` for the rest.

| File | Variant | What changes |
|---|---|---|
| `astar.py` | A* | search ordered by cost + estimate of the cost left (Manhattan distance + unavoidable vias) |
| `short_first.py` | shortest nets first | starting net order sorted by bounding-box half perimeter |
| `mst_pins.py` | MST pin order | pins connected in Prim's order instead of file order |

Other files:
- `run.py`: same commands as the main `run.py`, using the chosen variant; prints stats to stderr
- `generate.py`: generates input files (`gen_*.txt`)
- `run_experiments.py`: runs all variants and saves the results

## Run by hand
Uncomment one `VARIANT` line in `run.py`, then:
```
python run.py route FILE
python run.py draw FILE ROUTES
python generate.py W H NETS SEED VIA_COST OUTPUT_FILE
```

## Run everything
```
python run_experiments.py
```
Generates the inputs if missing, runs `grade.py` and `run.py` for every variant, and saves the grader output, routes and stats in `results/<variant>/`.
