# PMOS-002 Milestone 27 — timestep convergence assessment

`scripts/analyze_pmos002_convergence_m27.py` runs the Milestone 26 simulator at successively halved timesteps and compares bus/channel/diode/load energies, peak VDS, peak inductor current and peak temperature. It reports per-metric absolute and relative differences and a user-selected worst-metric tolerance.

Run:
```sh
python scripts/analyze_pmos002_convergence_m27.py data/example_pmos002_m26.json --levels 3 --tolerance 0.05
python -m unittest discover -s tests -v
```

A result marked converged means only that the selected reported metrics changed by less than the chosen relative tolerance between each adjacent timestep pair. It does not prove physical accuracy, model validity, complete energy conservation, ngspice agreement or silicon correlation.

Milestone 27 also fixes a stale configuration validation reference to the removed `recovery_charge_per_amp_s` setting in the Milestone 26 simulator.
