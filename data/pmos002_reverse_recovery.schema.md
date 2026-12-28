# PMOS-002 reverse-recovery extraction

CSV columns: `event_id,temperature_c,time_s,reverse_current_a`. Current is
entered as positive magnitude of reverse recovery. Each event needs at least
four unique samples at a single temperature.

Run:
```sh
python scripts/extract_pmos002_reverse_recovery.py measured_rr.csv --out pmos002_reverse_recovery_report.json
```

The report computes trapezoidal Qrr, peak reverse current, time to peak, an
exponential-tail time constant from log-linear regression where sufficient
positive tail samples exist, and optional event-level temperature slopes.

Measurement conditions must include diode forward current, commutation dI/dt,
reverse voltage, fixture, temperature and instrument bandwidth. Tail tau and
Qrr are phenomenological metrics; they do not infer carrier lifetime or
establish a physical recovery model. Results are not automatically injected
into the simulator.
