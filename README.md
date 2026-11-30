# DD2 Maze Router Project
Mikhael Khalil | Fall 2026 @ AUC

CSCE 3304 - Digital Design II, Project 2, Option 4: Lee maze router on 3 layers.

## Files
- `run.py`: reads the input, prints the output, handles the commands
- `router.py`: the router (Lee's algorithm, trace-back, design rules enforcement)
- `grade.py`: provided by the instructor along with the project handount for testing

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

## Status
- [x] core cases (open, block, tree)
- [x] block routed nets for later nets (save_net)
- [x] rip-up and re-route (multi, bus)
- [ ] draw
- [ ] experiments/
