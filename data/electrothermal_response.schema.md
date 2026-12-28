# Electrothermal response calculator

Power CSV:
```csv
time_s,power_w
0,0
0.001,2.0
0.002,1.0
```

Thermal JSON:
```json
{
  "branches": [
    {"rth_c_per_w": 0.4, "tau_s": 0.002},
    {"rth_c_per_w": 0.8, "tau_s": 0.2},
    {"rth_c_per_w": 1.2, "tau_s": 4.0}
  ]
}
```

Each Foster branch has thermal resistance R_i and time constant tau_i; equivalent branch capacitance is C_i=tau_i/R_i. The algorithm applies an exact first-order state update while holding power at the previous sample over each time interval. Total steady-state resistance is sum(R_i).

The output is a scalar thermal response estimate. Thermal parameters must be experimentally characterized for the same device, package, mounting, interface and cooling conditions. The calculator does not solve electrical-temperature feedback, spatial heat flow, hot spots or SOA. Synthetic fixture/configuration values are examples only, not INCFAB device data.
