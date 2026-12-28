# PDK scope and limits

This v0.1 is a **software starter kit**, not a fabrication-ready PDK.

Included now:
- nominal illustrative SPICE subcircuit and model card
- sample testbenches
- starter layer map and placeholder design-rule file
- initial repository structure

Not included / not yet validated:
- process-specific implant, trench, epitaxy, oxidation, metallization recipes
- calibrated BSIM/HiSIM or power-device compact model
- voltage-dependent capacitance curves, Qg, Qrr, SOA, avalanche and thermal model
- verified DRC/LVS decks, extraction rules, cell libraries, reliability data
- wafer test data or foundry process qualification

A vertical MOSFET needs process/device-specific geometry and parasitic modeling. The simple Level-1 core here is deliberately only a smoke-test stand-in.
