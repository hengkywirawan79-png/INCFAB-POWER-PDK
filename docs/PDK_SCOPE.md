# PDK scope and limits

INCFAB Power PDK v0.2 is an **experimental compact-model and simulation starter**, not a fabrication-ready PDK.

## v0.2 includes
- A parameterized ngspice VDMOS model card for a nominal silicon power-MOSFET research target
- A three-terminal device subcircuit
- DC transfer, DC output, and inductive-switching smoke-test netlists
- A shell regression runner and GitHub Actions smoke-test workflow
- A model-interface and calibration guide

## What the model can represent
The generic VDMOS model class provides a more power-device-oriented approximation than the v0.1 Level-1 MOS core. Its model parameters include series resistances, gate resistance, gate-source capacitance, voltage-dependent gate-drain capacitance controls, and intrinsic diode-related parameters. Actual behavior depends on the simulator implementation and model parameterization.

## Not included or not validated
- Foundry process definition, implant/epitaxy/trench/oxide/metallization recipes
- TCAD-extracted or measured-silicon model parameters
- Calibrated capacitance-versus-voltage and gate-charge curves
- Verified body-diode reverse recovery, avalanche, breakdown, SOA, short-circuit, or ruggedness behavior
- Coupled electrothermal self-heating model or calibrated thermal impedance
- Verified DRC/LVS decks, parasitic extraction, device layout cells, or mask data
- Wafer data, process control limits, reliability qualification, or manufacturing signoff

All numerical values are placeholders for exercising the simulation workflow. They must not be used to claim performance or safe operating limits.
