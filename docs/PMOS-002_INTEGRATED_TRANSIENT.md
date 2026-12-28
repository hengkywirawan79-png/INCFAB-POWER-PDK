# PMOS-002 Milestone 25 — integrated transient demonstrator

## Purpose
`scripts/simulate_pmos002_integrated.py` joins the implicit two-variable gate/drain terminal-charge step from Milestone 24 to a lumped inductor/load state update and a one-pole thermal state. It writes sampled CSV traces and a JSON summary.

## Run
```sh
python scripts/simulate_pmos002_integrated.py data/example_pmos002_integrated.json
python -m unittest discover -s tests -v
```

## Numerical structure
At each time sample, the script solves gate and drain charge balance simultaneously through `solve_pmos002_charge_step.solve_charge_step`. It then advances inductor current with the lumped equation
`L di/dt = Vbus - VDS - Rload*i`. Channel power drives a one-pole thermal state, and the resulting temperature is passed into the next charge solve, providing lagged electrothermal feedback.

## Reported diagnostics
- Gate/drain charge residuals and their maximum absolute value.
- Channel energy, diode-loss energy, load-resistor energy and bus-input energy.
- Peak drain voltage, inductor current and temperature.

The energy quantities are partial accounting only. The report deliberately labels energy balance as diagnostic-only because it omits complete capacitor/inductor stored-energy accounting, parasitic elements, gate-driver energy, diode dynamics and thermal-boundary energy.

## Important limitations
This is a reduced-order research demonstrator, not a validated compact model or a production circuit simulator. The diode is a piecewise resistive clamp; reverse-recovery carrier storage is not dynamically modeled here. The inductor update is explicit Euler while gate/drain charge is solved implicitly. Temperature feedback is lagged by one sample and only affects the channel model through its temperature argument. There is no measured-silicon calibration, ngspice correlation, TCAD, package extraction, SOA or reliability qualification. Synthetic/default parameters are illustrative.

Before relying on results, run timestep-convergence studies, compare against independently constructed ngspice circuits, and correlate with measured double-pulse and thermal data.
