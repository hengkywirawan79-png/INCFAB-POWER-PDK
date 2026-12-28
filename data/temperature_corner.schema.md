# Temperature-corner VDMOS candidate schema

The JSON root requires `schema_version: "1.0"` and a `corners` array with at least two entries. Every corner supplies:
- `corner_name`: unique SPICE-safe library section identifier.
- `temperature_c`: unique numeric characterization temperature.
- `model_name`: unique SPICE-safe model identifier.
- `parameters`: a complete parameter set accepted by `generate_vdmos_candidate.py`.
- `provenance`: `device_id`, `data_status` and source details.
- `approval`: `engineering_reviewed` after actual independent review.

The renderer creates separate ngspice `.lib` sections. Select one section at a time using `.lib "generated_file.lib" CORNER_NAME`. It deliberately does not interpolate between corners or infer VDMOS parameters from square-law temperature trends. Each corner must be independently validated against measured data at that temperature. Synthetic values are for software tests only.
