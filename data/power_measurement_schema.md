# v0.4 power measurement analyzer CSV

Use one device, one temperature and one measurement setup per CSV. Required header:

```csv
measurement_type,voltage_v,current_a,capacitance_f,time_s,gate_voltage_v,gate_charge_c,temperature_c
```

Supported `measurement_type` values:
- `rds_on`: `voltage_v` is measured VDS and `current_a` is ID; supply points in the ohmic region.
- `ciss`, `coss`, `crss`: `voltage_v` is VDS and `capacitance_f` is the measured capacitance.
- `gate_charge`: supply `gate_charge_c` and `gate_voltage_v` points in acquisition order or monotonic charge order.
- `diode_forward`: `current_a` and `voltage_v` are the forward I-V points.
- `diode_reverse_recovery`: `time_s` and signed `current_a` samples over the explicitly selected integration window.

The analyzer reports measured curves and basic derived metrics. It does not infer Miller plateau boundaries, normalize test conditions, remove fixture parasitics, or generate calibrated compact-model parameters. Keep raw instrument files and metadata separately; document bus voltage, gate resistance, gate drive, di/dt, temperature, probe bandwidth, fixture, calibration and device identifier.
