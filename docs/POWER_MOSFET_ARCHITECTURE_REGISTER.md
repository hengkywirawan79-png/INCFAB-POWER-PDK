# INCFAB Power MOSFET Architecture Register — Milestone 16

**Purpose:** establish a device-architecture research register before attempting process-specific layouts or compact models.

**Scope boundary:** this is a technology-planning document, not a foundry process design kit, validated process recipe, device model, or fabrication instruction. All performance statements below are qualitative trade-offs; no numerical ratings are implied.

## Architecture portfolio

| ID | Architecture | Core structure | Potential strengths | Main engineering challenges | Reuse outlook |
|---|---|---|---|---|---|
| PMOS-001 | Planar vertical DMOS | Planar gate over vertical drift/current path | Mature reference architecture; useful baseline for model and process learning | Cell pitch, channel density, gate resistance, drift-region resistance | Highest baseline compatibility with established silicon power-MOSFET flows |
| PMOS-002 | Trench-gate MOSFET | Gate trench forms vertical channel along trench sidewall | Higher channel density; lower specific on-resistance potential | Trench etch/profile, oxide integrity, corner electric field, gate charge and process control | High where trench etch and conformal gate oxidation/fill exist |
| PMOS-003 | Shielded-gate trench | Trench gate plus shield/source-connected field plate region | Potentially lower gate-drain charge and switching loss trade-off | Additional trench/insulation complexity, field shaping, parasitic capacitance control | Medium; needs a more specialized trench module |
| PMOS-004 | Superjunction MOSFET | Alternating p/n charge-compensated drift columns | Lower drift resistance at a given blocking-voltage class potential | Charge balance, deep-column formation, epitaxy/multi-epitaxy or deep-trench fill, termination design | Lower; process-specific and difficult to retrofit |
| PMOS-005 | Lateral power MOSFET (LDMOS) | Lateral channel and drift region in a surface device | Integrates naturally with some BCD/RF/IC platforms; useful for integrated power | Large area for high voltage, RESURF/drift optimization, substrate isolation and hot-carrier reliability | High on a compatible BCD/analog process; not a drop-in vertical discrete MOSFET |
| PMOS-006 | Split-gate / multi-gate power MOSFET | Multiple gate segments or independently controlled gate regions | Potential control of channel and field distribution; research path for gate-charge trade-offs | More terminals/routing, oxide reliability, parasitics, control complexity and manufacturability | Research candidate; requires device/process co-design |

## Recommended development order

1. **PMOS-001 Planar vertical DMOS:** keep as the reference device and maintain the existing VDMOS compact-model baseline.
2. **PMOS-002 Trench-gate:** first alternative architecture for comparative cell/process study.
3. **PMOS-003 Shielded-gate trench:** follow after trench baseline and gate-charge characterization.
4. **PMOS-005 LDMOS:** develop as a separate integrated-power branch, not as a direct replacement for the vertical device.
5. **PMOS-004 Superjunction:** pursue only after a credible charge-balance and column-process capability is identified.
6. **PMOS-006 Split-/multi-gate:** maintain as exploratory R&D until process feasibility and terminal models are demonstrated.

## Common comparison record

For every candidate, record at minimum:

- target blocking-voltage class and intended application (target only, not a rating);
- drift-region concept, substrate/epitaxy assumptions and termination concept;
- channel/gate geometry and gate-oxide assumptions;
- body/contact arrangement and parasitic body-diode path;
- process modules required and which are available in the intended fabrication line;
- expected trade-offs in specific on-resistance, gate charge, output capacitance, switching loss and ruggedness;
- electrothermal path, package assumptions and test conditions;
- model level and evidence status (conceptual, analytical, simulated, measured, independently validated);
- design-rule, DRC, LVS and extraction status.

## Evidence and release gates

- **G0 Concept:** architecture described; no performance claim.
- **G1 Process hypothesis:** required modules and integration sequence reviewed by a process engineer.
- **G2 Device simulation:** calibrated 2D/3D TCAD or equivalent physics-based analysis, with mesh and model provenance.
- **G3 Test structure:** layout and process-monitor plan reviewed; no claim of successful fabrication.
- **G4 Silicon characterization:** measured data with device identity, wafer/process split, test method, uncertainty and temperature.
- **G5 Compact model:** model fitted on training data and checked against held-out conditions.
- **G6 PDK candidate:** documented layout cells, rules, DRC/LVS/PEX methodology, model corners and release review.

A candidate must not advance based solely on qualitative expected benefits. The architecture register does not establish that any structure can be fabricated in a particular fab.

## INCFAB baseline decision

Keep the current silicon N-channel VDMOS as **PMOS-001 reference**. Do not replace its model with a trench, shielded-gate or superjunction model until a distinct device definition and evidence package exist. Treat LDMOS as a separate platform branch. The 60 V project label remains a design target only, not a verified breakdown rating.
