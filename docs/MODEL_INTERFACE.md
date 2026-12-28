# Model interface: INCFAB_NMOS_60V

## Terminals
`INCFAB_NMOS_60V D G S`
- D: drain
- G: gate
- S: source

## Model card
The model is instantiated through the ngspice VDMOS model class. Current placeholder parameters are stored in `models/incfab_power_si_60v.lib`.

| Parameter group | Purpose | Status |
|---|---|---|
| VTO, KP | Threshold and transconductance scale | Illustrative |
| RD, RS, RG | Drain, source, and gate series resistance | Illustrative |
| CGS, CGDMAX, CGDMIN, A | Gate capacitance controls | Illustrative |
| IS, N, CJO, M, VJ, TT | Diode-related parameters | Illustrative |
| BV, IBV | Breakdown-region model controls | Not a rating |

## Temperature
The model declares a nominal temperature reference. Simulator temperature sweeps can be used to explore the model implementation, but there are no fitted temperature coefficients or measured temperature corners in this repository. Do not interpret a temperature sweep as validated silicon behavior.

## Parameter update policy
When measured data becomes available:
1. Keep raw measurement files immutable and versioned.
2. Record device lot, wafer, die, geometry, test setup, calibration, and temperature.
3. Fit parameters using training data and reserve independent holdout curves.
4. Store fit scripts, parameter files, residual plots, and simulator version.
5. Do not overwrite the placeholder baseline without a changelog and validation report.
