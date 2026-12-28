# Calibration and qualification checklist

## Electrical characterization
- Transfer curves: Id-Vgs at multiple Vds and temperatures
- Output curves: Id-Vds at multiple Vgs and temperatures
- RDS(on) versus gate voltage, drain current, and temperature
- Threshold-voltage distribution and temperature dependence
- Breakdown voltage and leakage versus temperature
- Ciss, Coss, Crss versus Vds
- Gate charge: Qg, Qgs, Qgd under specified test conditions
- Body-diode Vf, reverse recovery Qrr/trr, and temperature dependence
- Switching waveforms and switching energy under defined parasitic/test conditions

## Thermal and reliability characterization
- Transient thermal impedance Zth(t) and steady-state thermal resistance
- Safe operating area, unclamped inductive switching, avalanche energy
- Short-circuit withstand and repetitive stress limits
- Gate-oxide, package, bond-wire, and interconnect reliability
- Statistical distributions across wafer, lot, and temperature

## Model-development workflow
1. Freeze device structure, process stack, terminal definitions, and measurement conditions.
2. Generate TCAD structures and mesh; calibrate physical models against measured data.
3. Extract compact-model parameters from multiple bias points and temperatures.
4. Fit capacitance and charge data independently; verify charge conservation and smoothness.
5. Fit diode forward and reverse-recovery behavior.
6. Add and calibrate an electrothermal network; validate transient and steady-state response.
7. Run holdout-corner validation, regression tests, and independent review.
8. Publish parameter provenance, model version, simulator version, limitations, and test evidence.

## Release gate
No model is described as calibrated until it has been correlated against traceable TCAD and/or measured-silicon data over a documented operating range.
