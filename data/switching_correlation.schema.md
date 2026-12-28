# Paired switching-correlation CSV schema

Required header:
```csv
condition_id,event_id,event_type,data_source,time_s,vds_v,id_a,vgs_v
```

Each event must have separate `measured` and `simulated` traces with identical `condition_id`, `event_id` and `event_type`. Event type is `turn_on` or `turn_off`. Time must be strictly increasing in input order; each trace needs at least three samples.

The script independently integrates VDS*ID and calculates peak voltage/current and sample-to-sample slew metrics for both traces. It reports absolute and percentage differences. It does not time-align or interpolate the traces, deskew probes, filter noise, de-embed parasitics, or infer standardized Eon/Eoff. Only compare traces acquired/simulated under matching bus voltage, load current, gate drive/resistance, temperature, device/package, fixture, sample rate and event window. Preserve raw measurement files and acquisition metadata.
