# INCFAB Power PDK v0.6

**Status:** experimental compact-model, measurement-analysis and ngspice calibration framework. Not a foundry PDK; not qualified for tapeout, safety-critical use, or fabrication.

## Device baseline
- N-channel silicon power MOSFET research target using ngspice VDMOS.
- 60 V is a project target label, not a verified breakdown rating.
- Baseline model values remain illustrative and uncalibrated.

## v0.3–v0.5
- DC square-law extraction scaffold: `scripts/fit_dc_parameters.py`.
- Power measurement analyzer: `scripts/analyze_power_measurements.py`.
- Explicit VDMOS candidate card generator: `scripts/generate_vdmos_candidate.py`.
- Synthetic fixtures are software tests only; they are not silicon data.

## v0.6 ngspice-in-the-loop DC calibration
- `scripts/calibrate_vdmos_dc.py`: bounded black-box optimization against measured transfer and output points using repeated ngspice operating-point simulations.
- Fits VTO, KP, RD and RS; other VDMOS parameters remain fixed.
- Requires a reviewed starting configuration, measured-data provenance and explicit parameter bounds.
- `tests/test_calibrate_vdmos_dc.py`: unit tests for netlist construction, current parsing and optimizer bounds.

Run:
```sh
python -m unittest discover -s tests -v
python scripts/calibrate_vdmos_dc.py measured_dc.csv reviewed_device_config.json --out dc_calibration_report.json
```

The calibration script requires ngspice on PATH. It does not rewrite model libraries. Validate fitted parameters against held-out measured curves and independent test conditions before engineering use.

## Existing ngspice regression
Install ngspice and run `sh scripts/run_regression.sh`.

## Qualification boundary
No measured silicon calibration is included in this repository. No verified DRC/LVS, PEX, process recipe, SOA, thermal/reliability qualification or fabrication data is included.



## v0.7 empirical power-curve fitting
- `scripts/fit_power_curves.py`: fits empirical Ciss/Coss/Crss voltage curves with a bounded power-law model and estimates body-diode IS/N from forward I-V points at one temperature.
- `tests/test_fit_power_curves.py`: synthetic recovery, temperature-consistency and fixture integration tests.
- `data/power_curve_fit.schema.md`: input requirements, methods and mapping limitations.

Run:
```sh
python scripts/fit_power_curves.py data/example_synthetic_power.csv --out power_curve_fit.json
python -m unittest discover -s tests -v
```

These are empirical candidate fits, not validated compact-model parameters. Ciss/Coss/Crss can contain overlapping device capacitances and must not be blindly mapped to CJO. Diode IS/N fitting excludes series resistance and high-current effects. The checked-in fixture is synthetic. No measured silicon calibration or qualification is claimed.


## v0.8 temperature-trend extraction
- `scripts/analyze_temperature_trends.py`: extracts empirical RDS(on)-versus-temperature trends and body-diode forward-voltage temperature slope at a common current.
- `tests/test_analyze_temperature_trends.py`: tests synthetic RDS(on), diode temperature trend and insufficient-temperature rejection.
- `data/temperature_trend.schema.md`: defines test conditions and extraction limits.
- `data/example_synthetic_temperature.csv`: synthetic multi-temperature fixture for software testing only.

Run:
```sh
python scripts/analyze_temperature_trends.py data/example_synthetic_temperature.csv --out temperature_report.json
python -m unittest discover -s tests -v
```

The trend extractor requires at least two temperatures. Keep current, gate drive, pulse width, fixture and measurement method consistent. It does not correct self-heating or extract VTO/KP temperature coefficients, and it does not update model cards. The example fixture is synthetic, not measured silicon data.

## License
Apache-2.0 for original repository contents.


## Switching waveform analysis
- `scripts/analyze_switching_waveforms.py`: analyzes explicitly windowed turn-on/turn-off waveforms, integrates VDS*ID and reports peak voltage/current and sample-to-sample slew rates.
- `tests/test_analyze_switching_waveforms.py`: unit tests for energy integration, slew metrics and CSV loading.
- `data/switching_waveform.schema.md`: waveform schema and acquisition requirements.
- `data/example_synthetic_switching.csv`: synthetic transition waveforms for software testing only.

Run:
```sh
python scripts/analyze_switching_waveforms.py data/example_synthetic_switching.csv --out switching_report.json
python -m unittest discover -s tests -v
```

Energy is integrated only over the user-supplied window. This tool does not deskew probes, de-embed parasitics, infer standardized Eon/Eoff or establish SOA/reliability. Synthetic waveforms are not measured device data.


## Double-pulse switching testbench
- `testbenches/double_pulse.cir`: two-pulse inductive switching stimulus for observing turn-on and turn-off behavior with the baseline illustrative VDMOS model.
- `scripts/run_regression.sh` now includes the double-pulse netlist in the ngspice smoke-test sequence.

Run:
```sh
ngspice -b testbenches/double_pulse.cir
# or run all netlists
sh scripts/run_regression.sh
```

The 12 V, 100 uH and gate-drive values are simulation stimuli only. This netlist is not a standardized double-pulse test procedure and does not establish switching ratings, SOA, avalanche capability or device qualification. Use calibrated hardware measurements and a documented test fixture for physical characterization.

## CI corrections
The Python workflow exposed four test issues in the earlier switching/thermal commits: an overestimated expected energy integral, an over-strict numerical fit tolerance, a thermal input-order validation bug and an incorrectly escaped ngspice current parser expression. These have been corrected in subsequent commits; confirm the newest workflow run before treating the suite as passing.


## Foster electrothermal response calculator
- `scripts/calculate_electrothermal_response.py`: calculates junction-temperature rise from a sampled power waveform and a user-supplied multi-branch Foster thermal network.
- `tests/test_calculate_electrothermal_response.py`: checks analytic one-pole response, multi-branch superposition and input validation.
- `data/electrothermal_response.schema.md`: defines power-waveform and thermal-network formats.
- `data/example_synthetic_power_waveform.csv` and `data/example_foster_thermal_network.json`: synthetic/example inputs only.

Run:
```sh
python scripts/calculate_electrothermal_response.py \\
  data/example_synthetic_power_waveform.csv \\
  data/example_foster_thermal_network.json \\
  --ambient-c 25 --out electrothermal_response.json
python -m unittest discover -s tests -v
```

This milestone computes a thermal response from supplied power; it does not yet solve closed-loop electrical-temperature feedback in ngspice. Foster parameters must be measured for the actual device/package and mounting boundary conditions. The scalar result is not an SOA, junction-temperature or safety rating.


## Temperature-resolved DC extraction
- `scripts/fit_dc_temperature.py`: fits square-law DC candidates independently at each temperature, then estimates linear VTO and beta trends.
- `tests/test_fit_dc_temperature.py`: tests multi-temperature extraction, linear trend calculation and single-temperature rejection.
- `data/dc_temperature.schema.md`: specifies transfer/output measurements with a temperature column.
- `data/example_synthetic_dc_temperature.csv`: synthetic two-temperature fixture for software testing only.

Run:
```sh
python scripts/fit_dc_temperature.py data/example_synthetic_dc_temperature.csv --out dc_temperature_report.json
python -m unittest discover -s tests -v
```

The fitted square-law VTO/beta trends are empirical candidates, not direct ngspice VDMOS temperature coefficients. Use measured silicon data at three or more controlled temperatures where possible. This script does not alter model cards or qualify a device.


## Temperature-corner VDMOS candidate library
- `scripts/generate_temperature_corners.py`: renders independently selectable ngspice library sections from complete, explicitly reviewed parameter sets at multiple temperatures.
- `tests/test_generate_temperature_corners.py`: checks section generation, duplicate/insufficient corners and review gating.
- `data/temperature_corner.schema.md`: documents the configuration and selection syntax.
- `data/example_synthetic_temperature_corners.json`: synthetic software fixture only; values are not measured or calibrated.

Run after replacing the example values with independently reviewed device-specific parameter sets:
```sh
python scripts/generate_temperature_corners.py data/example_synthetic_temperature_corners.json --out generated/incfab_temperature_corners.lib
```

Select one section in a netlist with `.lib "generated/incfab_temperature_corners.lib" T25`. The generator does not interpolate temperatures, convert square-law fit results into VDMOS parameters, or qualify a device. Every corner requires independent measured-data validation. Synthetic example approval is solely a test fixture and is not real engineering approval.

## Regression environment correction
ngspice smoke-test netlists now select the named model-library section explicitly using `.lib "models/incfab_power_si_60v.lib" INCFAB_POWER_SI_60V`, rather than treating a sectioned library as a plain include.


## Milestone 14 — paired switching correlation
- `scripts/correlate_switching.py`: pairs measured and simulated turn-on/turn-off waveforms by condition and event, integrates VDS*ID, compares peaks and slew rates, and reports absolute/percentage errors.
- `tests/test_correlate_switching.py`: tests pairing, energy/error calculations, missing traces and time-order validation.
- `data/switching_correlation.schema.md`: defines the paired waveform data contract.
- `data/example_synthetic_switching_correlation.csv`: synthetic paired traces for software tests only.

Run:
```sh
python scripts/correlate_switching.py data/example_synthetic_switching_correlation.csv --out switching_correlation_report.json
python -m unittest discover -s tests -v
```

Pair measured and simulated traces only when bus voltage, load current, gate drive/resistance, temperature, device/package, fixture and event window match. The script does not time-align, interpolate, deskew, filter or de-embed traces. Integrated energy is a windowed VDS*ID integral, not automatically standardized Eon/Eoff. No model fitting or device qualification is performed. The example traces are synthetic.

## ngspice transient batch-mode fix
The inductive switching and double-pulse netlists execute `tran` from explicit `.control` blocks for batch-mode compatibility. This addresses the CI failure where standalone `.tran` directives were not executed by the configured smoke-test command.

## Milestone 15 — compact-model validation scorecard
- `scripts/validate_model_scorecard.py`: compares paired measured/simulated scalar observations and reports MAE, RMSE, maximum absolute error, MAPE and NRMSE.
- `tests/test_validate_model_scorecard.py`: covers error calculations, optional threshold evaluation, zero-span handling, duplicate observations and mixed-unit rejection.
- `data/model_validation_scorecard.schema.md`: documents the input contract and limitations.
- `data/example_synthetic_model_validation.csv`: synthetic example only.

Run:
```sh
python scripts/validate_model_scorecard.py data/example_synthetic_model_validation.csv --out model_validation_scorecard.json
python scripts/validate_model_scorecard.py data/example_synthetic_model_validation.csv --max-nrmse-pct 10
python -m unittest discover -s tests -v
```

The optional NRMSE threshold is a user-reviewed numerical screen, not an industry acceptance limit. Match measured and simulated values only under equivalent documented test conditions. This scorecard does not align waveforms, propagate uncertainty, fit parameters, update model cards or establish device qualification. Example values are synthetic, not measured silicon.

## Milestone 16 — power MOSFET architecture register
- `docs/POWER_MOSFET_ARCHITECTURE_REGISTER.md`: compares planar vertical DMOS, trench-gate, shielded-gate trench, superjunction, LDMOS and split-/multi-gate concepts, including process reuse, risks and evidence gates.
- `data/power_mosfet_architecture_register.yaml`: machine-readable architecture register.
- Baseline decision: retain the existing VDMOS model as the planar vertical DMOS reference; treat LDMOS as a separate integrated-power branch. No alternative architecture is claimed to be fabricated or validated.

The register is conceptual. Qualitative trade-offs are not measured performance results. A candidate must progress through process review, physics-based simulation, test-structure review, measured silicon characterization and held-out compact-model validation before it can be considered for a PDK candidate. The 60 V label remains a project target, not a verified breakdown rating.

## Milestone 17 — PMOS-002 trench-gate development specification
- `docs/PMOS-002_TRENCH_GATE_DEVELOPMENT.md`: conceptual cross-section, terminals, geometry register, operating principles, process-module hypothesis, characterization plan, model strategy and evidence gates.
- `data/pmos002_geometry_template.json`: blank geometry/process/evidence template; null values are intentional.
- `data/pmos002_geometry_template.md`: field definitions and measurement provenance requirements.

No geometry dimensions, process recipe, TCAD results, measured silicon, compact-model calibration or fabrication capability are claimed. Trench etch, corner control, trench dielectric and gate fill require explicit process-capability review. PMOS-001 remains the reference device.

## Milestone 18 — PMOS-002 analytical electrical model candidate
- `scripts/model_pmos002.py`: channel/drift-current approximation, empirical terminal-capacitance proxies, body diode and first-order temperature trends.
- `tests/test_model_pmos002.py`: unit tests for polarity, monotonic trends, parameter validation and temperature behavior.
- `docs/PMOS-002_ELECTRICAL_MODEL.md`: equations, operating scope, calibration needs and limitations.
- `data/pmos002_model_parameters.schema.md`: model parameter contract.

This is an uncalibrated analytical behavioral candidate, not a geometry-derived compact model. Capacitances are not charge-conserving; Coss is only a provisional proxy. No ngspice subcircuit is published until the model's charge and power-device behavior can be validated. Defaults are illustrative, not measured silicon data.


## Milestone 19 — PMOS-002 charge-conserving terminal-charge candidate
- `scripts/model_pmos002.py`: adds analytically integrated nonlinear gate-drain charge, three-terminal charge partition and gate-charge path evaluation.
- `tests/test_model_pmos002.py`: adds charge-sum conservation, differential-capacitance consistency, gate-charge path and domain tests.
- `docs/PMOS-002_ELECTRICAL_MODEL.md`: records the equations and remaining model limitations.

The charge partition conserves total terminal charge by construction, but it is not a fully physical compact model. Coss remains a Cgd-only proxy; reverse recovery, avalanche, electrothermal feedback and ngspice transient validation remain open.

## Milestone 20 — PMOS-002 dynamic switching experiment
- `scripts/simulate_pmos002_transient.py`: implicit gate-charge transient driven through a gate resistor, prescribed VDS commutation trajectory, power/energy reporting and a simple first-order thermal state.
- `reverse_recovery_pulse()`: exponential Qrr waveform-shape helper for sensitivity experiments.
- `tests/test_simulate_pmos002_transient.py`: gate-drive, prescribed trajectory, energy, gate-resistance and Qrr-decay tests.
- `data/example_pmos002_transient.json`: illustrative simulation input.
- `docs/PMOS-002_DYNAMIC_SWITCHING.md`: governing assumptions and limitations.

This is not a self-consistent switching circuit simulation: VDS(t) is prescribed and load current is not solved. Qrr is a pulse-shape helper, not a carrier-storage diode model. Thermal response is simplified and not fully coupled into the electrical solution. Example values are synthetic.

## Milestone 21 — PMOS-002 coupled inductive circuit candidate
- `scripts/simulate_pmos002_circuit.py`: reduced-order coupled gate, drain and inductor transient solver with a freewheel diode, simplified reverse-recovery state and one-pole thermal response.
- `tests/test_simulate_pmos002_circuit.py`: six software tests for current ramp, gate switching, bounded drain voltage, energy/temperature, recovery pulse and input validation.
- `data/example_pmos002_circuit.json`: illustrative 24 V inductive-load configuration.
- `docs/PMOS-002_CIRCUIT_SIMULATION.md`: topology, equations, assumptions and validation requirements.

This remains a reduced-order behavioral experiment. It uses explicit Euler, lumped Cds, approximate gate capacitance, a piecewise diode and simplified reverse recovery. No ngspice correlation or measured-data validation is claimed. Run timestep-convergence and energy-balance checks before extending its use.

## Milestone 22 — PMOS-002 timestep-convergence analysis
- `scripts/analyze_pmos002_convergence.py`: reruns the reduced circuit solver at successively halved time steps and compares channel energy, peak drain voltage, peak inductor current, peak device power and peak modeled temperature.
- `tests/test_analyze_pmos002_convergence.py`: tests refinement levels, reported metrics and input validation.
- `docs/PMOS-002_NUMERICAL_CONVERGENCE.md`: report schema, interpretation and limitations.

The optional tolerance is only a numerical sensitivity screen. It does not establish physical accuracy, energy conservation, ngspice agreement or device qualification. Explicit solver clipping and simplified device physics can still produce converged but physically incorrect results.

## Milestone 23 — PMOS-002 nonlinear drain-source charge
- `scripts/model_pmos002.py`: adds an independent empirical nonlinear Cds(VDS) law and its analytic integrated Qds(VDS). The terminal charge partition now includes Qds, preserving Qg + Qd + Qs = 0 algebraically. Coss candidate is Cgd + Cds.
- `tests/test_model_pmos002.py`: adds derivative consistency, independent Cds contribution and odd-charge tests.
- `scripts/simulate_pmos002_circuit.py`: updates the drain-node KCL using the integrated terminal drain charge and an implicit scalar solve.
- `docs/PMOS-002_ELECTRICAL_MODEL.md` and `data/pmos002_model_parameters.schema.md`: document the added parameters and assumptions.

Cds parameters remain illustrative and uncalibrated. The charge partition is a lumped behavioral candidate, not geometry-derived depletion physics or a validated compact model. Gate/drain charge coupling is not yet solved as a fully coupled nonlinear matrix; measured Coss(Qoss) and held-out switching validation remain required.

## Milestone 24 — coupled nonlinear gate/drain charge step
- `scripts/solve_pmos002_charge_step.py`: solves gate and drain charge balance simultaneously using the existing terminal-charge partition, channel-current candidate and optional resistive diode clamp. Uses a finite-difference Jacobian and damped Newton iteration.
- `tests/test_solve_pmos002_charge_step.py`: checks charge residual convergence, gate-drive response and invalid timestep rejection.
- `docs/PMOS-002_COUPLED_CHARGE_SOLVER.md`: equations, run instructions and limitations.

This is a single-step solver, not yet a complete transient power-circuit simulation. The terminal-charge and channel models remain empirical and uncalibrated; the diode clamp is not physical reverse-recovery physics. A converged Newton solve proves only that the implemented equations were solved to the stated numerical tolerance. It does not prove physical accuracy, energy conservation or agreement with ngspice/measured silicon.


## Milestone 25 — integrated PMOS-002 transient demonstrator
- `scripts/simulate_pmos002_integrated.py`: integrates the Milestone 24 implicit gate/drain charge step with a lumped inductive-load update and lagged one-pole electrothermal feedback.
- `tests/test_simulate_pmos002_integrated.py`: checks charge residuals, energy diagnostics, thermal response and configuration validation.
- `docs/PMOS-002_INTEGRATED_TRANSIENT.md`: equations, run instructions and limitations.
- `data/example_pmos002_integrated.json`: illustrative simulation configuration only.

Run:
```sh
python scripts/simulate_pmos002_integrated.py data/example_pmos002_integrated.json
python -m unittest discover -s tests -v
```

This is a reduced-order research demonstrator, not a validated compact model. Diode reverse recovery is not dynamically modeled; the freewheel path is a piecewise resistive clamp. Inductor integration remains explicit Euler. Energy totals are partial diagnostics, not a closed energy-conservation proof. No measured-silicon calibration, ngspice correlation, TCAD, SOA or reliability qualification is claimed.


## Milestone 26 — diode recovery state and implicit inductor update
- `scripts/simulate_pmos002_m26.py`: adds a one-state reverse-recovery charge reservoir, backward-Euler inductor-current update, lagged thermal feedback and partial energy diagnostics.
- `tests/test_simulate_pmos002_m26.py`: tests recovery accumulation/decay, inductor update, energy residual and integrated smoke behavior.
- `docs/PMOS-002_MILESTONE_26.md`: model equations, run instructions and limitations.
- `data/example_pmos002_m26.json`: illustrative configuration.

Run:
```sh
python scripts/simulate_pmos002_m26.py data/example_pmos002_m26.json
python -m unittest discover -s tests -v
```

The recovery state is a phenomenological one-state approximation, not semiconductor carrier-transport physics. The energy residual is partial and omits output-capacitor storage, gate-driver energy, diode stored-charge energy, parasitics and thermal-boundary terms. No measured-silicon calibration or device qualification is claimed.


## Milestone 27 — timestep convergence assessment
- `scripts/analyze_pmos002_convergence_m27.py`: runs Milestone 26 at successively halved timesteps and compares energy, peak-voltage, peak-current and peak-temperature metrics.
- `tests/test_analyze_pmos002_convergence_m27.py`: tests report structure, invalid settings and the corrected Milestone 26 configuration validation.
- `docs/PMOS-002_MILESTONE_27.md`: defines the convergence interpretation and limitations.

Run:
```sh
python scripts/analyze_pmos002_convergence_m27.py data/example_pmos002_m26.json --levels 3 --tolerance 0.05
python -m unittest discover -s tests -v
```

Convergence is numerical consistency under timestep refinement only; it does not establish physical accuracy, complete energy conservation, ngspice agreement or silicon correlation.


## Milestone 28 — waveform energy ledger
- `scripts/analyze_pmos002_energy_ledger.py`: integrates synchronized bus, gate-driver, channel, diode and load powers; computes inductor magnetic-energy change and output/gate charge-path integrals.
- `tests/test_analyze_pmos002_energy_ledger.py`: tests power integration, inductor energy, input validation and report fields.
- `data/pmos002_energy_ledger.schema.md`: defines required waveform columns, units and sign conventions.

Run:
```sh
python scripts/analyze_pmos002_energy_ledger.py switching_waveforms.csv --inductance-h 100e-6
python -m unittest discover -s tests -v
```

The output is an energy-accounting diagnostic, not a closed energy-conservation proof. The output/gate charge path integrals are not guaranteed to equal absolute stored energy for a nonlinear multi-terminal device. All input waveforms must be synchronized and use documented sign conventions.


## Milestone 29 — PMOS-002 ngspice waveform correlation
- `scripts/correlate_pmos002_ngspice.py`: compares independently exported ngspice and INCFAB VDS/ID/VGS traces after explicit VGS-threshold event alignment.
- `tests/test_correlate_pmos002_ngspice.py`: tests alignment, waveform error metrics, switching-energy comparison and invalid inputs.
- `data/pmos002_ngspice_correlation.schema.md`: defines the waveform export contract and alignment limitations.

Run after exporting matching waveforms from both simulators:
```sh
python scripts/correlate_pmos002_ngspice.py exported_waveforms.csv --vgs-threshold-v 4.0
python -m unittest discover -s tests -v
```

The tool compares waveform exports; it does not generate an ngspice deck or execute ngspice. Threshold alignment is not probe deskew, and agreement between two uncalibrated behavioral models is not silicon validation.


## Milestone 30 — PMOS-002 ngspice reference circuit
- `models/incfab_pmos002_behavioral.subckt`: D/G/S behavioral candidate with channel, drift resistance, nonlinear Cgd/Cds charge currents, Cgs and body diode.
- `testbenches/pmos002_ngspice_reference.cir`: gate-driven 12 V inductive switching circuit with drain-current sensing and waveform export.
- `docs/PMOS-002_MILESTONE_30.md`: model scope, assumptions and run instructions.
- `scripts/run_regression.sh` includes this reference deck.

Run:
```sh
ngspice -b testbenches/pmos002_ngspice_reference.cir
```

The deck writes `pmos002_ngspice_reference.dat` in ngspice wrdata format. The subcircuit is an uncalibrated 25 C behavioral candidate. Parser compatibility, numerical stability and correlation remain to be verified; this is not a foundry compact model or silicon validation.


## Milestone 31 — PMOS-002 waveform export conversion
- `scripts/convert_pmos002_wrdata.py`: converts the reference deck's ngspice `wrdata` output to the Milestone 29 correlation CSV schema.
- `tests/test_convert_pmos002_wrdata.py`: verifies vector-column selection, drain-current sign convention, INCFAB sign passthrough and time-order validation.
- `data/pmos002_wrdata_conversion.schema.md`: documents the expected export vectors and conversion assumptions.

Run after the ngspice reference deck:
```sh
ngspice -b testbenches/pmos002_ngspice_reference.cir
python scripts/convert_pmos002_wrdata.py pmos002_ngspice_reference.dat ngspice.csv
```

Export the INCFAB simulator trace in the same five-column ngspice wrdata-compatible layout, convert it with `--source incfab`, append both CSV bodies under one header, then run the Milestone 29 correlator. Drain-current polarity is preserved because VDSENSE is oriented in the positive drain-to-source direction. The conversion is a format adapter, not proof of trace equivalence or model validity.


## Milestone 32 — PMOS-002 parameter sensitivity and discrete optimization
- `scripts/analyze_pmos002_sensitivity.py`: computes baseline metrics, one-at-a-time parameter effects, influence rankings and a bounded Cartesian parameter grid.
- Supports VTH, beta, drift resistance, Cgs, Cgd and Cds sweeps, plus other analytical-model parameters.
- Reports channel current, capacitances, terminal charges, quasi-static Eoss integral and body-diode current. Optional `peak_vds_proxy_v` uses a first-order `VDS + Lstray*|di/dt|` estimate.
- Optional target values and weights select the lowest-error candidate in the supplied discrete grid.
- `tests/test_analyze_pmos002_sensitivity.py`, `data/pmos002_sensitivity.schema.md` and `data/example_pmos002_sensitivity.json` document and test the workflow.

Run:
```sh
python scripts/analyze_pmos002_sensitivity.py data/example_pmos002_sensitivity.json --out pmos002_sensitivity_report.json
python -m unittest discover -s tests -v
```

The example targets are illustrative, not measured. This is analytical sensitivity screening and discrete candidate selection—not ngspice transient optimization, measured-data calibration, unique parameter identification or physical validation. Eoss and peak-VDS outputs are explicitly quasi-static/first-order proxies.


## Milestone 33 — PMOS-002 measured DC parameter extraction
- `scripts/extract_pmos002_dc.py`: performs bounded exhaustive grid extraction of threshold voltage, beta and drift resistance from measured DC observations.
- `tests/test_extract_pmos002_dc.py`: tests parameter recovery on synthetic data, profile reporting, invalid input and grid limits.
- `data/pmos002_dc_extraction.schema.md`: documents measurement columns, configuration and interpretation.
- `data/example_pmos002_dc_extraction.json`: example candidate grid only.

Input CSV columns: `vgs_v,vds_v,temp_c,id_measured_a`.

Run:
```sh
python scripts/extract_pmos002_dc.py measured_dc.csv data/example_pmos002_dc_extraction.json --out pmos002_dc_extraction.json
python -m unittest discover -s tests -v
```

The extractor fits the analytical Python DC surrogate, not the ngspice behavioral subcircuit or VDMOS card. The reported profile ranges are discrete-grid sensitivity indicators, not statistical confidence intervals. Use traceable measured data, document fixture and test conditions, and validate on held-out curves. No automatic model-card update, silicon accuracy or device qualification is implied. Unit-test data are synthetic.


## Milestone 34 — PMOS-002 nonlinear capacitance extraction
- `scripts/fit_pmos002_capacitance.py`: fits separate empirical nonlinear Cgd(V) and Cds(V) curves using a bounded deterministic grid search.
- `tests/test_fit_pmos002_capacitance.py`: tests synthetic curve fitting, separate curve handling and validation.
- `data/pmos002_capacitance_fit.schema.md`: input schema and fit interpretation.
- `data/example_pmos002_capacitance_fit.json`: example search bounds and grid configuration.

CSV input columns: `curve,voltage_v,capacitance_f`; supported curve labels are `cgd` and `cds`.

Run:
```sh
python scripts/fit_pmos002_capacitance.py measured_caps.csv --out pmos002_capacitance_fit.json
python -m unittest discover -s tests -v
```

This produces empirical candidate curve parameters and residuals. Capacitance bias protocol, terminal definitions, fixture parasitics and de-embedding must be recorded. The grid is bounded/discrete and parameter correlations can limit identifiability. No model-card update, silicon validation or qualification is implied.


## Milestone 35 — PMOS-002 reverse-recovery measurement extraction
- `scripts/extract_pmos002_reverse_recovery.py`: calculates captured-window Qrr by trapezoidal integration, peak reverse current, time-to-peak, exponential-tail tau candidate and optional temperature slopes.
- `tests/test_extract_pmos002_reverse_recovery.py`: synthetic test coverage for integration, tail fitting, temperature trends and CSV parsing.
- `data/pmos002_reverse_recovery.schema.md`: defines trace input and interpretation.
- `data/example_synthetic_pmos002_reverse_recovery.csv`: synthetic waveform fixture only.

CSV input columns: `event_id,temperature_c,time_s,reverse_current_a`; reverse current is positive magnitude.

Run:
```sh
python scripts/extract_pmos002_reverse_recovery.py measured_rr.csv --out pmos002_reverse_recovery_report.json
python -m unittest discover -s tests -v
```

Qrr and exponential-tail time constant are phenomenological, window- and test-condition-dependent metrics. They do not identify carrier lifetime or uniquely map into the Milestone 26 one-state reservoir. Preserve raw data and document forward current, commutation slew, reverse voltage, temperature, fixture and bandwidth. No physical calibration or qualification is claimed.


## Milestone 36 — coupled multi-branch electrothermal feedback
- Updated `scripts/simulate_pmos002_integrated.py` to support optional Foster multi-branch thermal networks within its transient loop.
- Each branch uses the exact one-pole update for prior-step channel power; summed branch temperature rise is passed to the coupled electrical charge solver on the next step.
- `tests/test_simulate_pmos002_electrothermal.py`: tests multi-branch reporting and invalid branch rejection.
- `data/pmos002_electrothermal.schema.md`: describes configuration and coupling boundaries.

Configuration example:
```json
{"thermal_branches":[{"rth_c_per_w":0.8,"tau_s":0.0002},{"rth_c_per_w":1.5,"tau_s":0.02}]}
```
The existing scalar `thermal_rth_c_per_w` and `thermal_tau_s` remain the fallback one-pole option.

This is reduced-order, lagged electrothermal feedback, not a calibrated thermal network. Device/package/mounting-specific measured Foster parameters are needed. Diode recovery temperature feedback, spatial gradients, several energy terms and qualification remain outside this implementation; no SOA or safe-junction rating is implied.

## Milestone 37 — SOA and avalanche waveform screening
- `scripts/analyze_pmos002_soa.py`: reports peak VDS/ID/power, integrated VDS×ID energy, optional temperature threshold checks, and an avalanche excess-voltage energy candidate.
- `tests/test_analyze_pmos002_soa.py`: validates metrics, candidate-limit reporting, avalanche calculation, monotonic time and missing-temperature handling.
- `data/pmos002_soa.schema.md`: input schema and important model boundaries.
- Synthetic input and candidate thresholds: `data/example_synthetic_pmos002_soa.csv`, `data/example_pmos002_soa_limits.json`.

Run:
```sh
python scripts/analyze_pmos002_soa.py data/example_synthetic_pmos002_soa.csv data/example_pmos002_soa_limits.json --out soa_screen.json
python -m unittest discover -s tests -v
```
This is an arithmetic screening utility, not pulse-width-specific SOA modeling, validated EAS measurement, device rating, or design approval. All thresholds are user-entered candidates; transient thermal impedance and qualification evidence are absent.

## Milestone 38 — gate-driver co-design resistance sweep
- `scripts/analyze_pmos002_gate_driver.py`: first-order sweep for external gate resistance, gate peak-current candidate, charge/Miller interval, switching-loss candidate, gate-drive loss, and approximate resistor loss split.
- `tests/test_analyze_pmos002_gate_driver.py`: checks resistance-speed tradeoff and input validation.
- `data/pmos002_gate_driver.schema.md`: equations, data contract and limitations.
- Example input: `data/example_pmos002_gate_driver.json`.

Run:
```sh
python scripts/analyze_pmos002_gate_driver.py data/example_pmos002_gate_driver.json --out gate_driver_report.json
python -m unittest discover -s tests -v
```
This is a simplified analytical sweep: constant peak gate current, symmetric transition approximation, and no nonlinear Miller plateau dynamics, parasitic inductance, Coss, reverse recovery or thermal loop. Results are candidates only and require device-condition-matched gate-charge data and validation against SPICE and double-pulse measurements.

## Milestone 39 — switching-loss design-space optimization
- `scripts/optimize_pmos002_switching.py`: Cartesian grid search across gate-drive voltage, switching frequency, drain current and external gate resistance.
- Ranks feasible candidates by estimated switching plus gate-drive loss; supports optional limits on Miller interval, peak gate current and total loss.
- `tests/test_optimize_pmos002_switching.py`: tests grid enumeration, constraint filtering and invalid inputs.
- `data/pmos002_switching_optimization.schema.md`: equations and limitations.
- Example grid: `data/example_pmos002_switching_optimization.json`.

Run:
```sh
python scripts/optimize_pmos002_switching.py data/example_pmos002_switching_optimization.json --out switching_optimization.json
python -m unittest discover -s tests -v
```
The objective is a first-order estimate using Qg*Vdrive*f and VDS*ID*Qgd/Ipeak. It is not a validated loss optimizer: actual Miller plateau, asymmetric switching, parasitics, Coss, reverse recovery, EMI, thermal feedback and SOA are not resolved. Validate candidate points with nonlinear SPICE and device-specific double-pulse/thermal measurements.

## Milestone 40 — package parasitic screening
- `scripts/analyze_pmos002_package.py`: compare package resistance and inductance candidates; estimate I·R drops, L·di/dt voltage excursions, conduction loss and stored magnetic energy.
- `tests/test_analyze_pmos002_package.py`: checks overshoot arithmetic, inductance sensitivity and input validation.
- `data/pmos002_package_parasitics.schema.md`: input schema, equations and limitations.
- Example package cases: `data/example_pmos002_package_parasitics.json`.

Run:
```sh
python scripts/analyze_pmos002_package.py data/example_pmos002_package_parasitics.json --out package_report.json
python -m unittest discover -s tests -v
```
This is a magnitude-oriented screening estimate, not a signed commutation-loop simulation. Mutual coupling, package/PCB frequency response, nonlinear capacitance, avalanche and thermal effects are not modeled. Use extracted or measured parasitics and validate with SPICE plus double-pulse testing.
