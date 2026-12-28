# PMOS-002 package parasitic screening schema

Top-level inputs: bus_voltage_v, drain_current_a, drain_current_slew_a_per_s,
gate_current_a, gate_current_slew_a_per_s, gate_drive_voltage_v, packages[].
Each package entry has a name and non-negative drain/source/gate resistance
(ohm) and inductance (H).

First-order estimates:
- Resistive drop: R*I
- Inductive voltage: L*di/dt
- Conduction loss: I^2*R
- Stored magnetic energy: 0.5*L*I^2
- Estimated peak drain voltage: bus voltage + drain resistive drop +
  drain inductive overshoot candidate.
- Effective gate-drive estimate subtracts source bounce, gate resistance drop
  and gate inductive kick from the applied gate drive.

These are magnitude-oriented screening equations, not a signed circuit
solution. Mutual coupling, loop geometry, current commutation, package/PCB
frequency response, nonlinear Coss, avalanche/clamping and thermal effects
are omitted. Supply extracted or measured parasitics for the actual package
and layout; validate with a commutation-loop SPICE model and double-pulse
measurement before drawing voltage/SOA conclusions.
