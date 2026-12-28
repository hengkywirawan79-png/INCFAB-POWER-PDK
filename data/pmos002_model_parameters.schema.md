# PMOS-002 model parameter schema

The optional JSON override file for `scripts/model_pmos002.py` is a flat object. Omitted fields use script defaults. Unknown keys are rejected.

| Key | Unit | Meaning |
|---|---|---|
| vth_ref_v | V | Threshold candidate at reference temperature |
| beta_ref_a_per_v2 | A/V² | Square-law transconductance coefficient |
| lambda_per_v | 1/V | Channel-length modulation coefficient |
| r_drift_ohm | ohm | Lumped drift-region series resistance |
| cgs_f | F | Constant gate-source capacitance |
| cgd0_f | F | Zero-bias gate-drain capacitance coefficient |
| cgd_floor_f | F | High-bias Cgd floor |
| cgd_vj_v | V | Empirical Cgd voltage scale |
| cgd_exponent | dimensionless | Empirical Cgd exponent |
| cds0_f | F | Zero-bias drain-source capacitance coefficient |
| cds_floor_f | F | High-bias drain-source capacitance floor |
| cds_vj_v | V | Empirical Cds voltage scale |
| cds_exponent | dimensionless | Empirical Cds exponent |
| diode_is_a | A | Diode saturation-current candidate |
| diode_ideality | dimensionless | Diode ideality factor |
| diode_series_ohm | ohm | Diode series resistance |
| vth_tempco_v_per_c | V/°C | Linear threshold temperature coefficient |
| mobility_temp_exponent | dimensionless | Mobility power-law exponent |
| resistance_tempco_per_c | 1/°C | Linear drift-resistance coefficient |
| reference_temp_c | °C | Reference temperature |

Defaults are synthetic/illustrative. Never equate these to PMOS-001 VDMOS parameters or measured PMOS-002 properties. Parameter fitting requires provenance and held-out validation.
