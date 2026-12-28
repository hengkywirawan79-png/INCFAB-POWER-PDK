# PMOS-002 self-consistent circuit simulation candidate

## What this milestone adds

`scripts/simulate_pmos002_circuit.py` solves a reduced low-side inductive-switching circuit with coupled state variables:
- Gate voltage from a gate driver and lumped gate capacitance.
- Drain voltage from channel current, inductor current, freewheel diode current and lumped Cds.
- Inductor current from bus voltage, drain voltage, inductance and load resistance.
- A simplified stored-charge state for a reverse-recovery current pulse.
- A one-pole thermal response driven by channel dissipation.

The solver uses explicit Euler integration. It reports sampled waveforms, peak drain voltage/current/power, temperature and integrated channel energy.

## Circuit topology and sign convention

A DC bus feeds an inductor and resistive load into the MOSFET drain. The MOSFET source is grounded. A freewheel diode returns current from the drain node to the bus. When the MOSFET turns on, current rises through the inductor and channel. When it turns off, the drain rises and the diode conducts, allowing inductor current to decay.

## Numerical equations

- dIL/dt = (Vbus − VDS − Rload·IL)/L
- dVDS/dt = (IL − ID − ID,diode − Irecovery)/Cds
- dVGS/dt ≈ (Vdrive − VGS)/(Rg·Cgate,eff)

The gate capacitance is approximated from fixed Cgs, a user-supplied Cgd term and the PMOS-002 empirical Cgd candidate. The diode uses a piecewise forward-drop/resistance law. Reverse recovery is a simplified stored-charge pulse, not a physical carrier-storage model.

## Run

```sh
python scripts/simulate_pmos002_circuit.py data/example_pmos002_circuit.json
python -m unittest discover -s tests -v
```

## Limitations and validation requirements

This is a reduced-order behavioral circuit experiment, not a SPICE replacement or validated compact model. It uses lumped Cds rather than a voltage-dependent drain charge; gate-drain coupling is approximated rather than solved from a full capacitance matrix; diode reverse recovery is simplified; thermal feedback is one-pole and weakly coupled; explicit Euler requires timestep-convergence checks. The model does not include package parasitics, avalanche, nonlinear diode junction capacitance, or a calibrated SOA.

Before use beyond software exploration:
1. Check timestep convergence and energy balance.
2. Compare waveforms with an independently constructed ngspice circuit.
3. Calibrate against deskewed double-pulse measurements.
4. Validate on held-out voltage, current, gate-resistance and temperature conditions.
5. Replace all synthetic parameters with traceable device/package data.
