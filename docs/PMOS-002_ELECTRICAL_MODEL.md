# PMOS-002 electrical model candidate

## Status and scope

This is an uncalibrated analytical behavioral candidate for software experiments. It is not a BSIM/HiSIM-class compact model, not a geometry-derived trench model, and not a qualified ngspice model. The coefficients are illustrative starting values, not extracted device parameters.

## Implemented in `scripts/model_pmos002.py`

- Channel current: piecewise triode/saturation square-law approximation with channel-length modulation.
- Drift resistance: implicit series-drop solution by bounded bisection.
- Gate capacitances: constant Cgs and empirical voltage-dependent Cgd.
- Drain-source depletion branch: independent empirical nonlinear Cds law integrated into Qds; Coss candidate is Cgd + Cds under the stated grounded-source convention.
- Body diode: Shockley-plus-series-resistance equation solved numerically.
- Temperature: empirical threshold, mobility and drift-resistance trends.

The diode current function uses positive anode-to-cathode voltage. The device evaluator reports its body-diode current for the supplied drain voltage using the opposite polarity convention (body/source-to-drain).

## Important limitations

1. No trench geometry, field crowding, JFET/constriction region, channel mobility degradation, velocity saturation, avalanche, self-heating feedback, trapping or oxide reliability physics.
2. Cds is an independent empirical voltage law, not derived from trench geometry, depletion-region TCAD or measured Coss data. The resulting Coss candidate is still uncalibrated.
3. The three-terminal charge partition conserves total terminal charge algebraically, but it is a lumped approximation and does not establish physical accuracy or a complete multi-terminal compact model.
4. The temperature laws are first-order empirical trends, not process-calibrated coefficients.
5. The Python implementation is the reference for this milestone. No ngspice subcircuit is published yet because a defensible mapping to a simulator's charge and power-device equations has not been validated.

## Run

```sh
python scripts/model_pmos002.py --vgs 8 --vds 5 --temp-c 25
python -m unittest discover -s tests -v
```

## Calibration data required

At minimum: transfer/output curves over temperature; pulsed RDS(on); Ciss/Coss/Crss versus VDS and frequency; gate-charge curves; body-diode I-V and reverse recovery; switching waveforms with deskewed probes and documented fixture parasitics. Record wafer/process split, geometry, package, measurement uncertainty and provenance.

Do not use the candidate for device selection, SOA, avalanche, thermal safety or fabrication decisions.


## Milestone 19 — terminal-charge formulation (research improvement)

The model now defines a three-terminal charge set:
- Qgs = Cgs × (Vg − Vs)
- Qgd = − integral[Cgd(Vds − Vg) d(Vds − Vg)]
- Qds = integral[Cds(Vds − Vs) d(Vds − Vs)]
- Qg = Qgs + Qgd
- Qd = −Qgd + Qds
- Qs = −Qgs − Qds

Therefore Qg + Qd + Qs = 0 by construction. The integrated empirical Cgd law is analytic, including the special exponent-one logarithmic case. It uses an even extension in VDS−VGS so the numerical charge function remains defined when VGS exceeds VDS; this is a mathematical stabilization choice, not a claim that the physical capacitance is symmetric. The numerical derivative of Qg with respect to Vg at fixed drain/source is checked against the declared Ciss proxy.

A path-based gate-charge calculator accepts a sequence of (VGS,VDS) samples and reports gate charge relative to the initial sample. A Miller-like region can emerge from the chosen VDS trajectory and Cgd law; it is not a self-consistent switching solution or a calibrated Miller plateau prediction.

**Remaining limitations:** this is a lumped three-terminal charge partition, not a full surface-potential compact model. Coss is now represented as Cgd + Cds, with Cds an independent empirical depletion-charge candidate. It is not calibrated to measured Coss and is not derived from a physical depletion geometry. No Qrr/reverse-recovery dynamics, avalanche, charge trapping, self-heating feedback, or ngspice transient integration is included. Charge conservation alone does not establish physical accuracy.
