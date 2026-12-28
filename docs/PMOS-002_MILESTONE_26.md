# PMOS-002 Milestone 26 — recovery state and implicit inductor update

## Added
- `scripts/simulate_pmos002_m26.py`: integrated candidate with a one-state reverse-recovery reservoir, backward-Euler inductor update, lagged thermal feedback and partial energy diagnostics.
- `tests/test_simulate_pmos002_m26.py`: recovery accumulation/decay, implicit inductor, energy residual and integrated smoke tests.

## Reverse-recovery approximation
While the freewheel diode conducts, stored charge is accumulated as a simple current-time integral. Once forward current ceases, the model emits `Irr = Qrr/tau` and decays charge exponentially. This is a phenomenological one-state approximation; it does not solve semiconductor carrier transport, lifetime, temperature dependence, softness or recovery waveform physics. Stored charge is accumulated as diode current multiplied by timestep. The recovery time constant controls the exponential extraction rate.

## Inductor update
The inductor state uses backward Euler:
`i[n+1] = (i[n] + dt*(Vbus - Vdevice)/L) / (1 + dt*R/L)`.
This improves numerical damping over explicit Euler but does not guarantee accuracy for every circuit or timestep.

## Energy diagnostics
The tool reports bus input, channel, diode and load-resistor energies, plus the change in inductor magnetic energy. The residual is partial: output-capacitor stored energy, gate-driver energy, diode stored-charge energy, parasitics and thermal-boundary terms are omitted. It is not a closed conservation proof.

## Run
```sh
python scripts/simulate_pmos002_m26.py data/example_pmos002_integrated.json
python -m unittest discover -s tests -v
```

All default/example values remain illustrative. No measured-silicon calibration, ngspice correlation, TCAD validation, SOA or reliability qualification is claimed.
