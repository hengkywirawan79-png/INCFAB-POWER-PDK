# v0.9 transient thermal extraction

Input CSV header:
```csv
time_s,temperature_rise_c,power_w
```

Requirements:
- At least four samples.
- Non-negative, strictly increasing elapsed time.
- Constant positive heating power for all samples.
- Non-negative temperature rise relative to the defined reference temperature.

The extractor calculates Zth(t)=temperature_rise/power and fits a one-pole Foster approximation:
```
Zth(t) = Rth * (1 - exp(-t/tau))
Cth = tau/Rth
```

This is a first-order characterization aid only. Real devices/packages often need multiple Foster or Cauer sections and careful boundary-condition, sensor-delay and interface characterization. Do not use the result as a junction-temperature limit, SOA rating or safety qualification. Preserve raw measurements and record mounting, interface material, cooling, sensor location, power calibration and reference temperature.
