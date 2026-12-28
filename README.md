# INCFAB Power PDK v0.1

**Status:** preliminary, uncalibrated research kit. Not suitable for tapeout, safety-critical designs, or fabrication without foundry calibration and review.

## Baseline
- Device: N-channel vertical silicon trench MOSFET represented by a behavioral SPICE subcircuit
- Target class: 60 V (nominal research target; not a verified breakdown rating)
- Nominal gate drive: 10 V
- Temperature range target: -40 °C to 175 °C (not validated)
- Simulator: ngspice-compatible syntax
- Layout editor: KLayout (technology file is a starter)

## Contents
- `models/`: behavioral MOSFET + body diode + parasitic resistances, example model card
- `design_rules/`: placeholder geometry rules, clearly marked unqualified
- `layout/`: starter KLayout layer map
- `testbenches/`: DC and switching examples
- `docs/`: PDK scope, calibration checklist, roadmap

## Use
1. Install ngspice and run a testbench, e.g. `ngspice -b testbenches/dc_transfer.cir`.
2. Treat all values as illustrative. Do not interpret results as silicon performance.
3. Replace parameters with extracted/calibrated values from process/device data.

## License
Apache-2.0 for original repository contents. Device model is an illustrative educational approximation.
