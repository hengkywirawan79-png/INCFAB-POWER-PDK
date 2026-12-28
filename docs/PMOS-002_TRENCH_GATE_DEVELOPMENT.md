# PMOS-002 — Trench-Gate Silicon Power MOSFET Development Specification

**Milestone:** INCFAB Power PDK 17  
**Status:** conceptual device specification; not a process recipe, TCAD result, calibrated compact model, or fabrication-ready layout.

## 1. Objective and baseline

Develop a vertical N-channel trench-gate silicon power MOSFET as the first alternative to PMOS-001 planar vertical DMOS. Preserve the existing VDMOS model as the reference. PMOS-002 must receive its own device identifier, geometry record, model, test plan and evidence trail.

The repository's 60 V label remains a project target only. It is not a verified breakdown rating.

## 2. Conceptual cross-section and terminals

Top to bottom, the conceptual cell contains:
1. Source metallization and source/body contact.
2. N+ source regions adjacent to a P-body.
3. A gate electrode inside an etched trench, insulated from silicon by gate dielectric.
4. A vertical inversion channel along the trench sidewall through the P-body.
5. N-type drift epitaxy supporting the blocking voltage.
6. N+ substrate and backside drain contact.

Terminals:
- **G:** trench gate.
- **S:** source metal, normally tied to the P-body contact in the discrete-device baseline.
- **D:** backside drain.
- **B:** body region, internally source-connected for the baseline three-terminal device; expose a separate body terminal only in dedicated research structures.

The exact trench termination, cell topology, body contact, and edge termination are process-specific and remain open design decisions.

## 3. Geometry parameter register

Record values in SI units. The ranges below are deliberately not prescribed: derive them from target voltage, process capability, oxide reliability, TCAD and design-of-experiments. Do not copy generic dimensions into a mask set.

| Parameter | Symbol | Required definition |
|---|---|---|
| Cell pitch | Pcell | Repeating lateral cell distance |
| Trench width | Wtr | Etched trench opening |
| Trench depth | Dtr | Depth from silicon surface |
| Trench corner radius | Rcorner | Rounded bottom-corner geometry |
| Gate dielectric thickness | Tox | Sidewall and bottom dielectric definition |
| Gate electrode width | Wgate | Conductive fill geometry |
| P-body depth | Xbody | Junction depth / body profile definition |
| P-body dose/profile | Nbody(x) | Process profile, not a single assumed constant |
| N+ source depth | Xsource | Source junction depth |
| Drift thickness | Tdrift | Epitaxial drift-region thickness |
| Drift doping | Ndrift(x) | Vertical doping profile |
| Substrate thickness | Tsub | Wafer/device substrate definition |
| Edge termination | Termination | Guard ring, field plate or other reviewed structure |

Every geometry record must identify units, nominal value, tolerance, source of value, process split and evidence status. No nominal values are supplied in this conceptual document.

## 4. Device operation

### On-state
A positive gate bias forms an inversion channel along the trench sidewall in the P-body. Current flows from source through the channel into the vertical drift region and exits the backside drain. Contributions to on-resistance include channel, accumulation, JFET/constriction region (where present), drift, substrate, contacts and package.

### Off-state
With the gate below threshold, the channel is depleted/off. The drift region supports most of the drain voltage. Electric-field concentration near trench bottom corners and the gate dielectric is a major design concern. Field shaping, trench depth, dielectric geometry and termination must be evaluated together.

### Body diode
The P-body/N-drift junction creates an intrinsic body diode. Its forward behavior, reverse recovery, stored charge and interaction with switching conditions require independent characterization.

## 5. Process-module hypothesis

Potentially reusable modules:
- silicon substrate and epitaxial growth;
- lithography and hard-mask patterning;
- ion implantation and thermal activation;
- dielectric growth/deposition;
- polysilicon or other qualified gate fill;
- interlayer dielectric and contact formation;
- metallization and backside processing.

Specialized or capability-dependent modules:
- high-aspect-ratio silicon trench etch with controlled profile;
- trench-bottom and corner damage removal/rounding;
- conformal, high-integrity trench gate dielectric;
- void-free conductive trench fill and etch-back;
- cell-specific body/source integration;
- high-voltage edge termination and field management.

A generic CMOS logic process must not be assumed to support these modules. A process-integration engineer and foundry must review compatibility, thermal budget, contamination rules, equipment capability and reliability requirements. This document intentionally gives no executable recipe, chemistry, temperatures, doses or etch settings.

## 6. Electrical characteristics to characterize

- Transfer: ID versus VGS at specified VDS and temperature.
- Output: ID versus VDS across gate biases and temperatures.
- Threshold: explicitly defined VGS at a stated reference current and drain bias.
- On-resistance: four-wire/pulsed measurement with stated gate drive, current, pulse width and temperature.
- Capacitance: Ciss, Coss and Crss versus VDS at stated frequency and bias.
- Gate charge: Qg versus VGS at stated drain voltage/current.
- Breakdown/leakage: measured with a documented fixture, ramp, temperature and current criterion.
- Body diode: forward I-V and reverse-recovery waveforms under defined commutation conditions.
- Switching: paired double-pulse measurements with probe deskew, fixture parasitics and event-window definitions.
- Thermal: transient thermal impedance and steady-state boundary conditions.

## 7. Compact-model plan

Do not force PMOS-002 into the PMOS-001 model card. First establish whether the chosen simulator supports an appropriate vertical trench power-MOSFET compact model. Candidate implementation paths:

1. A simulator-native power MOSFET model, if its equations and parameters represent the target structure and are documented.
2. A physics-informed subcircuit with explicit channel, drift resistance, nonlinear capacitances and body diode, where supported and validated.
3. A TCAD-derived lookup/behavioral model for research correlation, with clear interpolation/extrapolation limits.

The model must reproduce transfer/output curves, RDS(on), nonlinear terminal capacitances, gate charge, diode behavior, temperature dependence and switching waveforms. Parameter identifiability and correlation between parameters must be documented. Never label a square-law fit as a calibrated trench compact model.

## 8. Simulation and DOE plan

Before numerical simulation, define a target voltage class and boundary conditions. Build a controlled design-of-experiments matrix around:
- trench depth and width;
- cell pitch;
- gate dielectric thickness and corner shape;
- body profile and channel length;
- drift thickness and doping;
- termination geometry.

Outputs:
- electric-field distribution, especially trench bottom/corners;
- blocking behavior and leakage;
- channel density and on-state resistance decomposition;
- gate-drain and output capacitance;
- gate charge and switching trade-offs;
- sensitivity to geometry/process variation;
- electrothermal behavior.

Use calibrated semiconductor material, mobility, impact-ionization, interface and oxide models appropriate to the selected process. Mesh-convergence, boundary-condition and model-provenance records are mandatory. No TCAD results are claimed in this milestone.

## 9. Test structures and validation gates

| Gate | Required evidence | Exit criterion |
|---|---|---|
| G0 | Cross-section, terminal and parameter definitions | Device concept reviewed |
| G1 | Process capability and integration review | Required modules and risks documented |
| G2 | Calibrated TCAD/physics simulation | Mesh/model convergence and trade-offs reviewed |
| G3 | Test-key and termination layout review | DRC/LVS methodology and monitor plan reviewed |
| G4 | Fabricated test structures and measured data | Reproducible electrical and thermal characterization |
| G5 | Compact-model fitting and held-out validation | Error scorecard accepted for declared operating domain |
| G6 | PDK integration review | Models, cells, rules, corners, extraction and documentation reviewed |

## 10. Open decisions

The following are intentionally not assumed:
- exact blocking-voltage class and current target;
- discrete device versus integrated power cell;
- cell topology and termination;
- wafer/epitaxy platform;
- trench etch and gate-fill capability;
- oxide reliability target;
- simulator/model implementation path;
- packaging and thermal boundary conditions.

## 11. Engineering conclusion

Trench-gate is a plausible first alternative where trench etch, trench dielectric and fill capabilities exist. It is not automatically compatible with a standard CMOS logic line. Maintain PMOS-001 as the reference and advance PMOS-002 only through documented process review, physics-based simulation, test structures, measured silicon and held-out model validation.
