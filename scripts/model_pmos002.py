#!/usr/bin/env python3
"""PMOS-002 analytical trench-MOSFET behavioral candidate.

This is a transparent research surrogate, not a geometry-derived or calibrated
compact model. SI units are used internally except temperature (degC).
"""
from __future__ import annotations
import argparse, json, math

DEFAULTS = {
    "vth_ref_v": 3.0,
    "beta_ref_a_per_v2": 2.0,
    "lambda_per_v": 0.02,
    "r_drift_ohm": 0.02,
    "cgs_f": 1.0e-9,
    "cgd0_f": 2.0e-10,
    "cgd_floor_f": 2.0e-11,
    "cgd_vj_v": 5.0,
    "cgd_exponent": 0.7,
    "cds0_f": 1.0e-9,
    "cds_floor_f": 2.0e-11,
    "cds_vj_v": 8.0,
    "cds_exponent": 0.65,
    "diode_is_a": 1.0e-12,
    "diode_ideality": 1.5,
    "diode_series_ohm": 0.02,
    "vth_tempco_v_per_c": -0.002,
    "mobility_temp_exponent": 1.5,
    "resistance_tempco_per_c": 0.004,
    "reference_temp_c": 25.0
}

def _positive(name, value, allow_zero=False):
    if not math.isfinite(value) or value < 0 or (not allow_zero and value == 0):
        raise ValueError(f"{name} must be finite and {'non-negative' if allow_zero else 'positive'}")

def validate(p):
    for k in ("beta_ref_a_per_v2","r_drift_ohm","cgs_f","cgd0_f",
              "cgd_vj_v","diode_is_a","diode_ideality","diode_series_ohm"):
        _positive(k,p[k],allow_zero=(k in ("r_drift_ohm","diode_series_ohm")))
    for k in ("cgd_floor_f","cds_floor_f"):
        _positive(k,p[k],allow_zero=True)
    for k in ("cds0_f","cds_vj_v"):
        _positive(k,p[k])
    if min(p["cgd_exponent"],p["cds_exponent"],p["mobility_temp_exponent"]) < 0:
        raise ValueError("capacitance and mobility exponents must be non-negative")
    if p["reference_temp_c"] <= -273.15:
        raise ValueError("reference temperature is below absolute zero")

def parameters(overrides=None):
    p=DEFAULTS.copy()
    if overrides:
        unknown=set(overrides)-set(p)
        if unknown: raise ValueError("unknown parameter(s): "+", ".join(sorted(unknown)))
        p.update(overrides)
    validate(p)
    return p

def thermal_voltage(temp_c):
    if temp_c <= -273.15: raise ValueError("temperature below absolute zero")
    return 8.617333262e-5*(temp_c+273.15)

def _channel_current(vgs,vds,temp_c,p):
    dt=temp_c-p["reference_temp_c"]
    vth=p["vth_ref_v"]+p["vth_tempco_v_per_c"]*dt
    beta=p["beta_ref_a_per_v2"]*( (temp_c+273.15)/(p["reference_temp_c"]+273.15) )**(-p["mobility_temp_exponent"])
    vov=vgs-vth
    if vov <= 0 or vds <= 0: return 0.0
    if vds < vov:
        return beta*(vov*vds-0.5*vds*vds)*(1+p["lambda_per_v"]*vds)
    return 0.5*beta*vov*vov*(1+p["lambda_per_v"]*vds)

def drain_current(vgs_v,vds_v,temp_c=25.0,params=None):
    """Solve channel plus drift series drop by bisection; positive D-to-S current."""
    p=parameters(params)
    if temp_c <= -273.15: raise ValueError("temperature below absolute zero")
    if vds_v <= 0: return 0.0
    vth=p["vth_ref_v"]+p["vth_tempco_v_per_c"]*(temp_c-p["reference_temp_c"])
    if vgs_v <= vth: return 0.0
    lo,hi=0.0,max(1.0,abs(vds_v)/max(p["r_drift_ohm"],1e-12))
    for _ in range(100):
        mid=(lo+hi)/2
        v_internal=max(0.0,vds_v-mid*p["r_drift_ohm"])
        f=mid-_channel_current(vgs_v,v_internal,temp_c,p)
        if f>0: hi=mid
        else: lo=mid
    return (lo+hi)/2

def _cgd_from_vdg(vdg_v,p):
    # Even extension avoids a nonphysical singularity when VGS exceeds VDS.
    base=1+abs(vdg_v)/p["cgd_vj_v"]
    return p["cgd_floor_f"]+p["cgd0_f"]/base**p["cgd_exponent"]

def _integrated_cgd_charge(vdg_v,p):
    """Integral of even Cgd(|Vdg|) from zero to Vdg; coulombs."""
    vj=p["cgd_vj_v"]; m=p["cgd_exponent"]; x=abs(vdg_v)
    base=1+x/vj
    if abs(m-1.0)<1e-10:
        nonlinear=p["cgd0_f"]*vj*math.log(base)
    else:
        nonlinear=p["cgd0_f"]*vj*(base**(1-m)-1)/(1-m)
    magnitude=p["cgd_floor_f"]*x+nonlinear
    return math.copysign(magnitude,vdg_v)

def _cds_from_vds(vds_v,p):
    return p["cds_floor_f"]+p["cds0_f"]/(1+abs(vds_v)/p["cds_vj_v"])**p["cds_exponent"]

def _integrated_cds_charge(vds_v,p):
    """Odd extension of integral Cds(V) dV from zero to Vds; coulombs."""
    x=abs(vds_v); vj=p["cds_vj_v"]; exponent=p["cds_exponent"]
    base=1+x/vj
    if abs(exponent-1.0)<1e-10:
        nonlinear=p["cds0_f"]*vj*math.log(base)
    else:
        nonlinear=p["cds0_f"]*vj*(base**(1-exponent)-1)/(1-exponent)
    return math.copysign(p["cds_floor_f"]*x+nonlinear,vds_v)

def terminal_charges(vgs_v,vds_v,vs_v=0.0,params=None):
    """Three-terminal charge partition with Qg+Qd+Qs exactly zero."""
    p=parameters(params); vgs=vgs_v-vs_v; vdg=vds_v-vgs_v
    qgs=p["cgs_f"]*vgs; qgd=-_integrated_cgd_charge(vdg,p)
    qds=_integrated_cds_charge(vds_v-vs_v,p)
    qg=qgs+qgd; qd=-qgd+qds; qs=-qgs-qds
    return {"qg_c":qg,"qd_c":qd,"qs_c":qs}

def capacitances(vds_v,params=None,vgs_v=0.0):
    p=parameters(params); cgd=_cgd_from_vdg(vds_v-vgs_v,p); cds=_cds_from_vds(vds_v,p)
    return {"cgs_f":p["cgs_f"],"cgd_f":cgd,"cds_f":cds,
            "ciss_f":p["cgs_f"]+cgd,"crss_f":cgd,"coss_f":cgd+cds}

def gate_charge_path(points,params=None):
    """Return incremental gate charge along [(Vgs,Vds), ...] path samples."""
    if len(points)<2: raise ValueError("at least two (Vgs,Vds) path points required")
    p=parameters(params); rows=[]; q0=None
    for vgs,vds in points:
        q=terminal_charges(vgs,vds,params=p)["qg_c"]
        if q0 is None: q0=q
        rows.append({"vgs_v":vgs,"vds_v":vds,"gate_charge_c":q-q0})
    return rows

def body_diode_current(v_anode_cathode_v,temp_c=25.0,params=None):
    """Positive current from body-diode anode (body/source) to cathode (drain)."""
    p=parameters(params)
    vt=thermal_voltage(temp_c)*p["diode_ideality"]
    if v_anode_cathode_v <= 0: return 0.0
    # Solve V = n*Vt*ln(1+I/Is) + I*Rs without exponential overflow.
    lo,hi=0.0,max(p["diode_is_a"],v_anode_cathode_v/max(p["diode_series_ohm"],1e-9))
    for _ in range(100):
        mid=(lo+hi)/2
        drop=vt*math.log1p(mid/p["diode_is_a"])+mid*p["diode_series_ohm"]
        if drop>v_anode_cathode_v: hi=mid
        else: lo=mid
    return (lo+hi)/2

def evaluate(vgs_v,vds_v,temp_c=25.0,params=None):
    p=parameters(params)
    dt=temp_c-p["reference_temp_c"]
    r_scale=1+p["resistance_tempco_per_c"]*dt
    if r_scale <= 0: raise ValueError("temperature correction makes resistance non-positive")
    return {
      "id_a":drain_current(vgs_v,vds_v,temp_c,p),
      "capacitances":capacitances(vds_v,p),
      "body_diode_current_a":body_diode_current(-vds_v,temp_c,p),
      "temperature_c":temp_c,
      "vth_candidate_v":p["vth_ref_v"]+p["vth_tempco_v_per_c"]*dt,
      "drift_resistance_candidate_ohm":p["r_drift_ohm"]*r_scale,
      "model_status":"uncalibrated_analytical_behavioral_candidate"
    }

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vgs",type=float,required=True)
    ap.add_argument("--vds",type=float,required=True)
    ap.add_argument("--temp-c",type=float,default=25.0)
    ap.add_argument("--params",help="optional JSON parameter override file")
    ap.add_argument("--out")
    a=ap.parse_args()
    overrides=json.load(open(a.params)) if a.params else None
    result=evaluate(a.vgs,a.vds,a.temp_c,overrides)
    data=json.dumps(result,indent=2)
    if a.out: open(a.out,"w").write(data+"\n")
    else: print(data)

if __name__=="__main__": main()
