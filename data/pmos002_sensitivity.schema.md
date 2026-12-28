# PMOS-002 sensitivity and discrete optimization schema

The JSON configuration contains:
- `base_parameters`: optional overrides from `scripts/model_pmos002.py` defaults.
- `operating_point`: required `vgs_v`, `vds_v`; optional `temp_c`.
- `sweeps`: parameter name to a non-empty list of candidate values.
- `targets`: optional metric target map with `value` and optional positive `weight`.
- `parasitics`: optional `stray_inductance_h` and `di_dt_a_per_s` for a first-order voltage overshoot proxy.

The analyzer reports baseline electrical metrics, one-at-a-time parameter effects, metric influence rankings, a Cartesian discrete grid and—when targets are provided—the lowest weighted normalized target error in that grid. Grid size is limited to 10,000 candidates.

Metrics include channel current, Cgs/Cgd/Cds, Ciss/Coss/Crss, terminal charges, quasi-static Eoss integral and body-diode current. Optional peak VDS proxy is `VDS + Lstray*|di/dt|`.

Example:
```sh
python scripts/analyze_pmos002_sensitivity.py data/example_pmos002_sensitivity.json --out pmos002_sensitivity_report.json
```

Interpretation limits:
- This is a parameter sensitivity and discrete candidate-screening tool for the analytical Python model. It does not run ngspice or compare measured waveforms.
- Eoss is the integral of V*Cds(V), not switching loss measured in a circuit.
- Peak VDS is a simple inductive overshoot estimate, not a transient circuit solution.
- Grid optimum is only the best point among supplied discrete values and chosen target weights; it does not prove unique parameter identification or physical feasibility.
- Replace synthetic example targets with traceable measured targets before calibration work. No example is measured data.
