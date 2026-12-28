# INCFAB Power PDK v0.2

**Status:** experimental compact-model starter. Parameters are illustrative and uncalibrated. This is not a foundry PDK and is not qualified for tapeout, safety-critical use, or fabrication.

## Device baseline
- Device family: N-channel silicon power MOSFET, represented with ngspice's VDMOS compact-model class
- Nominal class: 60 V research target (not a verified breakdown rating)
- Nominal gate drive: 10 V
- Model includes a voltage-dependent gate-drain capacitance representation and intrinsic body-diode behavior supported by the VDMOS model
- Temperature behavior: simulator model temperature hooks are exposed; no temperature calibration data is supplied

## Repository
- `models/`: parameterized VDMOS model and three-terminal subcircuit
- `testbenches/`: transfer/output DC and inductive-switching smoke tests
- `scripts/run_regression.sh`: runs the netlists with ngspice
- `.github/workflows/ngspice.yml`: CI smoke-test workflow
- `design_rules/` and `layout/`: unqualified starter files, not foundry geometry rules
- `docs/`: model interface, scope, calibration checklist, roadmap

## Run locally
Install ngspice, then from the repository root:
```sh
bash scripts/run_regression.sh
```
Individual tests:
```sh
ngspice -b testbenches/dc_transfer.cir
ngspice -b testbenches/dc_output.cir
ngspice -b testbenches/switching_inductive.cir
```

## Important limitations
The VDMOS model is a generic compact-model approximation. The supplied parameter values are not extracted from silicon or TCAD. Switching waveforms, capacitance, gate charge, diode recovery, breakdown, SOA, thermal behavior, and reliability must not be treated as device specifications. No verified DRC/LVS, PEX, process recipe, or fabrication data is included.

## License
Apache-2.0 for original repository contents.
