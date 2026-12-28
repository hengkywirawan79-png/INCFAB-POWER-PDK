# Milestone 30 — PMOS-002 ngspice reference circuit

Files:
- `models/incfab_pmos002_behavioral.subckt`: three-terminal D/G/S behavioral device candidate.
- `testbenches/pmos002_ngspice_reference.cir`: 12 V bus, 0.2 ohm load, 100 uH inductor, gate resistor/driver and drain-current sense element.

The subcircuit implements a piecewise channel-current approximation, drift resistance, constant Cgs, nonlinear integrated Cgd/Cds charge currents using ngspice behavioral-source `ddt()`, and a body diode. Parameter values mirror the current analytical Python candidate where practical. Temperature is fixed at 25 C; no package parasitics, avalanche, reverse-recovery storage, self-heating, process geometry or calibration is included.

Run from repository root:
```sh
ngspice -b testbenches/pmos002_ngspice_reference.cir
```

The deck writes `pmos002_ngspice_reference.dat` in ngspice `wrdata` format with time plus VDS, ID, VGS and gate-source current vectors. Convert the export to the Milestone 29 CSV schema before correlation; this commit does not claim that export has been executed or validated.

This is a behavioral ngspice reference implementation, not a foundry compact model. Check ngspice parser compatibility and numerical stability in CI and compare the same model/circuit conditions before interpreting simulator differences. No silicon validation is implied.
