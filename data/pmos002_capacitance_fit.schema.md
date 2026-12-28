# PMOS-002 nonlinear capacitance extraction schema

CSV columns: `curve,voltage_v,capacitance_f`. Curve values are `cgd` or
`cds`; use non-negative voltage and positive capacitance, with at least four
unique bias points per curve.

Model candidate:
`C(V)=Cfloor+C0/(1+V/VJ)^M`

Run:
```sh
python scripts/fit_pmos002_capacitance.py measured_caps.csv --out pmos002_capacitance_fit.json
```

Optional JSON config may provide bounds for `floor_fraction`, `c0_multiplier`,
`vj_v`, `exponent`, and grid counts `floor,c0,vj,m`. The default deterministic
search is discrete and bounded. The report includes log-RMSE and absolute RMSE.
Results are candidate parameters only: capacitance measurements can reflect
terminal overlap, bias protocol, parasitic fixture capacitance and de-embedding.
No automatic model-card change, physical validation or qualification occurs.
