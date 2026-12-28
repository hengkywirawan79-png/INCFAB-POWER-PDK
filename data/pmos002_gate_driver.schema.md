# PMOS-002 gate-driver co-design schema

JSON keys: drive_voltage_v, total_gate_charge_c, miller_charge_c,
driver_resistance_ohm, internal_gate_resistance_ohm, switching_frequency_hz,
drain_voltage_v, drain_current_a, external_gate_resistance_sweep_ohm (list).

The script estimates peak gate current from total series resistance, charge-transfer
time from Qg/Ipeak, Miller interval from Qgd/Ipeak, switching energy using a
linear-overlap approximation, and gate-drive dissipation Qg*Vdrive*f. Losses
are split by series resistance as an approximate per-cycle energy distribution.

Assumptions are intentionally simple: peak current is treated as constant through
charge intervals, turn-on/off intervals are symmetric, and nonlinear plateau
dynamics, gate-loop inductance, driver output curves, Coss energy, reverse
recovery, deadtime and thermal behavior are omitted. Use as a resistance sweep
scaffold only. Validate with a device-specific double-pulse test and SPICE model.
