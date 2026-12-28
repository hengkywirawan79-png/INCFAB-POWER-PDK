# DC temperature-dependent extraction schema

CSV header:
```csv
measurement_type,vgs_v,vds_v,id_a,temperature_c
```

Each temperature group must contain at least six observations and both transfer and output measurements. At least two distinct temperatures are required; three or more are recommended to assess whether a linear trend is reasonable.

For each temperature, the script fits the existing square-law DC approximation parameters beta, VTO and lambda independently. It then reports ordinary least-squares linear trends for VTO and beta versus temperature, including R-squared. Beta's percentage slope is normalized to the lowest-temperature fitted beta.

This does not directly extract ngspice VDMOS VTO/KP temperature coefficients. The square-law approximation omits series resistance, self-heating, capacitance, body-diode behavior, leakage and many power-device effects. Use short controlled pulses, stable gate drive, calibrated temperature sensing and the same device/fixture at each temperature. Preserve raw data and do not extrapolate outside the measured range.
