# PMOS-002 timestep-convergence report

## Purpose
Compare scalar outputs from repeated simulations while halving the integration time step. This is a numerical sensitivity screen for the reduced-order circuit solver, not physical validation.

## Command
```sh
python scripts/analyze_pmos002_convergence.py data/example_pmos002_circuit.json --levels 3 --out pmos002_convergence.json
python scripts/analyze_pmos002_convergence.py data/example_pmos002_circuit.json --levels 4 --tolerance-pct 1.0
```

## Report fields
- `levels`: time step and scalar outputs for each run.
- `successive_comparisons`: absolute and relative differences between adjacent time-step levels.
- `finest_pair_max_relative_difference_pct`: largest relative difference among the last two runs and listed metrics.
- `tolerance_pct`: optional user-supplied numerical screen.
- `status`: numerical threshold result only; never device qualification.

## Metrics
Channel energy, peak drain voltage, peak inductor current, peak device power and peak modeled temperature.

## Important limitations
The explicit solver clips some state variables and uses simplified diode/device physics. A converged result can still be physically wrong. This report does not prove charge/energy conservation, compare against ngspice, deskew measurements, quantify uncertainty or validate any device rating. Choose tolerances based on engineering review, not the illustrative example.
