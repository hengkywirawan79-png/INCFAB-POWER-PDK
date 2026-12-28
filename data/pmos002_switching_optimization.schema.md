# PMOS-002 switching optimization schema

Required scalar inputs: total_gate_charge_c, miller_charge_c,
driver_resistance_ohm, internal_gate_resistance_ohm, drain_voltage_v.
Required non-empty sweep arrays: drive_voltage_v, switching_frequency_hz,
drain_current_a, external_gate_resistance_ohm.

Optional positive constraints: max_transition_time_s (applied to the
estimated Miller interval), max_gate_current_a, max_total_loss_w.

The script enumerates the Cartesian product and ranks feasible candidates by
estimated combined switching plus gate-drive loss, with shorter Miller interval
as tie-breaker. Switching energy is approximated as VDS*ID*Qgd/Ipeak;
gate-drive loss is Qg*Vdrive*f. This intentionally simplified estimate assumes
peak gate current throughout charge transfer and does not resolve actual gate
waveforms or turn-on/turn-off asymmetry.

This is a design-space screening tool only. Validate selected candidates with
device-specific gate-charge curves, nonlinear SPICE transient simulations,
double-pulse measurements, thermal measurements and EMI/SOA checks.
