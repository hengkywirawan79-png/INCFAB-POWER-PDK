# PMOS-002 coupled gate/drain charge-step solver

## Purpose

`scripts/solve_pmos002_charge_step.py` solves the gate and drain node charge-balance equations in one implicit time step. It is an incremental numerical experiment toward a coupled transient solver.

For old and new terminal states:

```
Qg(new) - Qg(old) = dt * (Vdrive - Vgs(new)) / Rg
Qd(new) - Qd(old) = dt * (IL - Id(new) - Idiode(new))
```

The diode is an optional piecewise resistive clamp. The nonlinear system is solved with a finite-difference Jacobian, damped Newton steps and bounded voltage iterates.

## Run

```sh
python scripts/solve_pmos002_charge_step.py --vgs-old 0 --vds-old 24 --dt 1e-9 --drive 8 --rg 5 --il 1
python -m unittest discover -s tests -v
```

## Output and interpretation

The JSON result includes VGS/VDS, gate and drain charge residuals, gate/channel/diode currents, iteration count and convergence flag. A non-converged result must not be used as a simulation point. The caller must reject it, reduce the timestep, or investigate the operating point.

## Limitations

- The device terminal-charge functions remain empirical and uncalibrated.
- The model's Qg/Qd partition is a simplified three-terminal behavioral construction, not a complete surface-potential model.
- Channel current uses the existing square-law/drift-resistance approximation.
- Diode behavior is a resistive clamp, not a physical body-diode charge-storage model.
- This is a single-step solver; it does not yet solve the inductor/load state, reverse recovery, or electrothermal network in the same coupled nonlinear system.
- Finite-difference Newton convergence is not proof of physical accuracy, energy conservation, numerical stability over long transients, or agreement with ngspice or measured silicon.

Use measured Qg/Qoss curves and held-out switching waveforms before parameter calibration or model claims.
