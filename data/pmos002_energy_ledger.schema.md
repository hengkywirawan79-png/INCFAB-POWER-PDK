# PMOS-002 energy ledger CSV schema

Required synchronized columns:
`time_s,bus_voltage_v,bus_current_a,gate_drive_v,gate_current_a,vds_v,ids_a,diode_voltage_v,diode_current_a,load_voltage_v,load_current_a,inductor_current_a,qoss_c,qgate_c`.

All columns are SI units. Time must be strictly increasing. Current and voltage signs must be chosen so bus/gate source power is positive into the circuit and channel/diode/load power is positive when dissipated. Inductor current and charge coordinates must use consistent terminal references.

The analyzer trapezoid-integrates terminal powers, calculates inductor magnetic-energy change, and computes path integrals of VDS*dQoss and Vdrive*dQgate. These path integrals are diagnostics, not guaranteed absolute stored energies in a multi-terminal nonlinear device. Use synchronized simulator or measurement data and document probe polarity, deskew and de-embedding. Missing parasitic, thermal and stored-charge terms remain outside the ledger.
