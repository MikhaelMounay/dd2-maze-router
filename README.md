# DD2 Maze Router Project
Mikhael Khalil | Fall 2026 @ AUC

CSCE 3304 - Digital Design II, Project 2, Option 4: Lee maze router on 3 layers.

## Files
- `draw.py`: the SVG picture for the draw command
- `grade.py`: provided by the instructor along with the project handout for testing
- `output/`: routes, stats and pictures of the main router on the public cases
- `report_bus_case/`: bus.txt runs for the report (via cost 1, 2, 5 and DR3 on/off)
- `experiments/`: alternatives study (A*, shortest nets first, MST pin order), see `experiments/README.md`

## Run
```
python run.py route FILE
python run.py draw FILE ROUTES
```

## Test
```
python grade.py maze --sub . --only core
python grade.py maze --sub .
```

## Experiments
Three alternatives, each changing one part of the router:
- A*: same branches as Lee, fewer searched points
- Shortest nets first: different starting net order
- MST pin order: pins connected in Prim's order

```
cd experiments
python run_experiments.py
```

Results are saved in `experiments/results/<variant>/`.

## Reports
- `slides.pdf`: full deck (problem, solution, alternatives study, and results and analysis based on bus.txt test case)
- `presentation.pdf`: 10-minute presentation deck
