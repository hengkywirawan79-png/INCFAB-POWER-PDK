# PMOS-002 ngspice correlation waveform schema

CSV header:
```csv
data_source,time_s,vds_v,id_a,vgs_v
```

Use exactly two data_source values: `ngspice` and `incfab`. Export synchronized VDS, ID and VGS traces for the same documented circuit conditions. Each source needs at least three samples and strictly increasing time.

Run:
```sh
python scripts/correlate_pmos002_ngspice.py exported_waveforms.csv --vgs-threshold-v 4.0
```

The tool finds the first linear VGS threshold crossing in each trace, shifts the INCFAB time axis to that crossing, and compares on ngspice sample times within the common overlap. It reports RMSE, normalized RMSE, maximum absolute error and signed VDS*ID window energy.

This alignment is not probe deskew. Use matching device parameters, bus/load/gate conditions, initial conditions, parasitics and solver tolerances. Save raw exports and full simulator decks. Do not treat correlation between two uncalibrated behavioral models as silicon validation.
