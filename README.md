# INCFAB Power PDK v0.3

**Status:** experimental compact-model and extraction framework. Not a foundry PDK; not qualified for tapeout, safety-critical use, or fabrication.

## Device baseline
- N-channel silicon power MOSFET research target, represented in ngspice using its generic VDMOS model.
- 60 V is a project target label, not a verified breakdown rating.
- v0.2 VDMOS card remains illustrative and uncalibrated.

## v0.3 measurement-driven DC extraction
- `data/measurement_schema.md`: measured-data CSV requirements.
- `data/example_synthetic_dc.csv`: clearly labelled illustrative fixture; not silicon data.
- `scripts/fit_dc_parameters.py`: dependency-free Python fit for a transparent square-law DC approximation (VTO, beta, lambda).
- `tests/`: unit tests for model behavior and fitting.
- `.github/workflows/python-extraction.yml`: automated Python tests.

Run:
```sh
python scripts/fit_dc_parameters.py data/example_synthetic_dc.csv --out fit_report.json
python -m unittest discover -s tests -v
```

The fitted square-law parameters are not directly interchangeable with ngspice VDMOS parameters. This scaffold deliberately does not claim to extract RD/RS, capacitance, gate charge, diode recovery, breakdown, SOA, thermal behavior, or reliability. Those require separate measured datasets and model-specific extraction/validation.

## Existing ngspice regression
Install ngspice and run:
```sh
sh scripts/run_regression.sh
```

## Qualification boundary
All v0.2 compact-model values remain illustrative. The synthetic CSV exists only to exercise software. A real extraction requires traceable measured Id-Vgs and Id-Vds data, device identity, temperature, test conditions, instrument calibration, repeatability, and independent validation. No verified DRC/LVS, PEX, process recipe, or fabrication data is included.

## License
Apache-2.0 for original repository contents.
