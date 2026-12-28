# v0.8 temperature-trend extraction

Run:
```sh
python scripts/analyze_temperature_trends.py multi_temperature_power.csv --out temperature_report.json
```

Input is the v0.4 power-measurement CSV schema. Supported rows:
- `rds_on`: positive VDS, ID and temperature; at least two distinct temperatures.
- `diode_forward`: positive VF, IF and temperature; at least two temperatures with overlapping current ranges and at least two points spanning the comparison current per temperature.

Outputs:
- RDS(on) median by temperature and a linear local coefficient referenced to the first temperature.
- Body-diode forward voltage versus temperature at a common comparison current, with linear slope and RMSE.

Experimental controls must hold current, gate voltage, pulse width, fixture and measurement method constant. The tool cannot detect or correct self-heating, fixture resistance, sensor lag or device-to-device variation. It does not extract VTO/KP temperature coefficients and does not write model cards. Results are candidate trends, not qualified compact-model parameters.
