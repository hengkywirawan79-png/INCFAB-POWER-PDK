# Switching waveform analyzer CSV

Header:
```csv
event_id,event_type,time_s,vds_v,id_a,vgs_v
```

- `event_id`: identifies one explicitly windowed transition.
- `event_type`: `turn_on` or `turn_off`.
- `time_s`: acquisition time in seconds, strictly increasing within an event.
- `vds_v`, `id_a`, `vgs_v`: simultaneous measured waveforms, with consistent polarity conventions.

The analyzer integrates VDS*ID using the trapezoidal rule over each supplied event window and reports signed and positive-clamped energy, peak values and sample-to-sample slew-rate maxima. It does not identify switching windows, infer standardized Eon/Eoff, deskew probes, de-embed fixture parasitics or apply filtering. Keep raw instrument waveforms and document bus voltage, load current, gate resistance/drive, temperature, probe bandwidth, sensor calibration, deskew, sampling rate, fixture and device identifier. Compare only measurements made with documented, consistent conditions.
