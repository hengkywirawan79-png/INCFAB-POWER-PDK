# PMOS-002 coupled electrothermal configuration

The integrated transient solver now supports a Foster multi-branch thermal
network in its electrical-temperature feedback loop. Configure optional
`thermal_branches` as a list of branches, each with positive:
- `rth_c_per_w`: branch thermal resistance (°C/W)
- `tau_s`: branch time constant (s)

Example:
```json
{"thermal_branches":[{"rth_c_per_w":0.8,"tau_s":0.0002},{"rth_c_per_w":1.5,"tau_s":0.02}]}
```

At each time step the branch state update uses prior-step channel power held
constant over the interval:
`theta_next = theta*exp(-dt/tau) + P_prev*Rth*(1-exp(-dt/tau))`.
Total junction-temperature rise is the sum of branch rises and is passed into
the charge solver's electrical temperature input. The existing scalar
`thermal_rth_c_per_w` / `thermal_tau_s` parameters remain the fallback
single-branch configuration.

This is a reduced-order, lagged electrothermal coupling, not a calibrated
thermal network. It omits temperature feedback on diode recovery state,
package spatial gradients, thermal boundary variation and complete energy
conservation. Foster parameters need measured characterization for the device,
package, mounting and cooling. No SOA or safe-junction rating is produced.
