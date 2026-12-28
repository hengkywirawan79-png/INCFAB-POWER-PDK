# PMOS-002 measured DC extraction

CSV columns (all SI units): `vgs_v,vds_v,temp_c,id_measured_a`.
Provide at least three finite, non-negative drain-current observations, including
at least one positive current. Keep test fixture, pulse width, gate drive,
temperature and instrument setup documented separately.

JSON configuration:
- `base_parameters`: optional overrides of `model_pmos002.DEFAULTS`.
- `parameter_grid`: non-empty lists for one or more of
  `vth_ref_v`, `beta_ref_a_per_v2`, `r_drift_ohm`.
- `profile_tolerance_fraction`: optional non-negative fractional RMSE allowance
  used to show parameter ranges among near-best grid points (default 0.05).

Run:
```sh
python scripts/extract_pmos002_dc.py measured_dc.csv reviewed_grid.json --out dc_extraction.json
```

The search is exhaustive over the supplied discrete grid (maximum 50,000
candidates). Reported profile ranges are grid sensitivity indicators, not
statistical confidence intervals. The script fits the analytical Python DC
surrogate only; it does not fit the ngspice VDMOS or behavioral subcircuit,
extract capacitance, estimate parameter covariance, update a model card, or
establish silicon qualification. Hold out complete curves/conditions for
independent validation. Synthetic measurements in unit tests are software
fixtures only.
