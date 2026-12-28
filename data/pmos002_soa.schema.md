# PMOS-002 SOA and avalanche screening data contract

CSV required columns: `time_s,vds_v,id_a`; optional `temp_c`. Time must be strictly increasing; current uses a non-negative magnitude convention.

JSON candidate limits may include positive thresholds: `vds_limit_v`, `id_limit_a`, `power_limit_w`, `energy_limit_j`, `temp_limit_c`, and optional `avalanche_voltage_v`.

The analyzer reports peak voltage/current/power, trapezoidal integral of VDS*ID, and temperature-limit comparisons when a temperature trace is present. With an avalanche voltage threshold it estimates excess-voltage energy as integral(max(VDS−threshold,0)*ID); this is an arithmetic screening quantity, not a validated avalanche energy (EAS) metric.

It does not implement pulse-width-specific SOA curves, transient thermal impedance, single-pulse/repetitive avalanche qualification, measurement de-embedding, uncertainty, or safety margin determination. Limits are user-entered candidate thresholds only; the output is not a datasheet rating or design approval.
