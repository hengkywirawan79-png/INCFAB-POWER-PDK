# PMOS-002 dynamic switching experiment

## Deliverable

`scripts/simulate_pmos002_transient.py` adds a quasi-static gate-driver transient experiment using the PMOS-002 terminal-charge function. It solves each gate step implicitly from the charge balance:

`Qg(Vgs_new,Vds_new) - Qg_old = (Vdrive - Vgs_new) * dt / Rg`

This produces gate-driver interaction and a Miller-like response when the externally supplied drain trajectory changes. It records VGS, VDS, gate current, channel current, instantaneous power, gate charge and a first-order thermal state. Switching-window energy is trapezoidally integrated from the simulated samples.

The script also provides a deliberately simple exponential reverse-recovery pulse helper:

`Irr(t) = Qrr/tau * exp(-t/tau)`

This helper is a waveform shape only. It does not model diode carrier storage, current commutation, temperature dependence or circuit interaction.

## Crucial modeling boundary

VDS(t) is an input trajectory, not solved from an inductive power circuit. The configured load current is descriptive metadata and is not used to solve the drain node. The transient therefore does not predict a complete switching event, standardized Eon/Eoff, or a physical Miller plateau. The Coss limitation from the prior milestone remains. The thermal network is a scalar first-order postprocessor-like feedback state; it is not coupled into the channel-current calculation within the same time step as a fully converged electrothermal solver would be.

## Run

```sh
python scripts/simulate_pmos002_transient.py data/example_pmos002_transient.json
python -m unittest discover -s tests -v
```

The example is synthetic. Replace all parameters with characterized device data and validate against held-out double-pulse measurements before using the output for design decisions.
