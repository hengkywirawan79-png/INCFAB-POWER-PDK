# v0.7 empirical power-curve fitting

Run:
```sh
python scripts/fit_power_curves.py data/example_synthetic_power.csv --out power_curve_fit.json
```

The input uses the v0.4 power-measurement CSV schema. Supported rows:
- `ciss`, `coss`, `crss`: voltage_v and capacitance_f; at least three unique, non-negative voltage points per curve.
- `diode_forward`: voltage_v, current_a and temperature_c; at least three positive-current points at one temperature.

Methods:
- Capacitance: bounded grid fit of the empirical relation C(V)=C0/(1+V/VJ)^M, scored in log space.
- Diode: linear regression of ln(I) against forward voltage to estimate IS and ideality factor N at the supplied temperature.

Outputs are candidate empirical parameters and residual metrics. They are not automatically written into the VDMOS model card. Capacitance parameters may not map one-to-one to a simulator's CJO/ grading parameters, especially when Ciss/Coss/Crss include overlapping device capacitances. Diode IS/N estimates exclude series resistance and high-current effects.

The checked-in example fixture is synthetic and validates software behavior only. Do not call it measured silicon data.
