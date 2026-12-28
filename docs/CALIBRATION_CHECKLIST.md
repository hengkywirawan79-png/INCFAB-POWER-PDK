# Calibration and qualification checklist

## Required data
- Transfer curves: Id-Vgs at multiple Vds and temperatures
- Output curves: Id-Vds over gate biases and temperatures
- RDS(on) versus Vgs, current, and temperature
- Vth distribution and temperature dependence
- Breakdown voltage and leakage versus temperature
- Ciss, Coss, Crss versus Vds
- Gate charge (Qg, Qgs, Qgd)
- Body diode Vf, reverse recovery (Qrr, trr)
- Switching waveforms under stated test conditions
- Thermal impedance Zth(t), transient and steady state
- SOA, avalanche, short-circuit and reliability characterization

## Workflow
1. Define device geometry and process stack.
2. Generate TCAD structures and mesh.
3. Calibrate physical models to measured data.
4. Fit compact model and verify across bias/temperature.
5. Build parameterized layout cells and verified DRC/LVS.
6. Run extraction and correlate circuit results against silicon.
7. Version, document, and release only after independent review.
