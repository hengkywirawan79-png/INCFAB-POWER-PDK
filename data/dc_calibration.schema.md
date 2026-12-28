# v0.6 DC calibration configuration

The calibration script consumes a v0.5 candidate JSON configuration plus bounded ranges:
```json
"calibration_bounds": {
  "VTO": [2.0, 4.0],
  "KP": [1.0, 20.0],
  "RD": [0.001, 0.1],
  "RS": [0.0001, 0.02]
}
```

The starting configuration must have `approval: engineering_reviewed` and provenance `data_status: measured`. The CSV must contain both transfer and output points in SI units. Each point is simulated as an independent ngspice operating-point deck. The optimizer minimizes current RMSE using bounded coordinate search.

Run:
```sh
python scripts/calibrate_vdmos_dc.py measured_dc.csv reviewed_device_config.json --out dc_calibration_report.json
```

The script requires ngspice on PATH. It fits only VTO, KP, RD and RS; other parameters are held fixed. It never edits or overwrites a model library. Use held-out data, documented test conditions, repeatability, parasitic de-embedding and independent engineering review before using the result. This is not a foundry extraction flow or device qualification.
