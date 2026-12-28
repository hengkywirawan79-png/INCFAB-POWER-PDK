#!/usr/bin/env python3
"""One-at-a-time and bounded grid sensitivity analysis for PMOS-002.

The switching-energy and voltage-overshoot outputs are explicitly analytical
proxies, not switching-circuit simulation results.
"""
from __future__ import annotations
import argparse, itertools, json, math
from pathlib import Path
from model_pmos002 import DEFAULTS, parameters, drain_current, capacitances, terminal_charges, body_diode_current, _integrated_cds_charge

MAX_CANDIDATES = 10000

def _finite(name, value):
    if not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    return float(value)

def _eoss(vds, p, steps=400):
    if vds <= 0: return 0.0
    dv=vds/steps
    total=0.0
    for i in range(steps+1):
        v=i*dv
        q=_integrated_cds_charge(v,p)
        weight=1 if i in (0,steps) else (4 if i%2 else 2)
        total += weight*v*(p["cds_floor_f"]+p["cds0_f"]/(1+v/p["cds_vj_v"])**p["cds_exponent"])
    return total*dv/3

def evaluate_metrics(params, op, parasitics=None):
    p=parameters(params)
    vgs=_finite("vgs_v",op["vgs_v"]); vds=_finite("vds_v",op["vds_v"])
    temp=_finite("temp_c",op.get("temp_c",p["reference_temp_c"]))
    caps=capacitances(vds,p,vgs)
    q=terminal_charges(vgs,vds,params=p)
    # Gate-drain charge at the requested operating point, with sign retained.
    qgd=-q["qd_c"] + _integrated_cds_charge(vds,p)
    result={
      "id_a":drain_current(vgs,vds,temp,p),
      "cgs_f":caps["cgs_f"],"cgd_f":caps["cgd_f"],"cds_f":caps["cds_f"],
      "ciss_f":caps["ciss_f"],"coss_f":caps["coss_f"],"crss_f":caps["crss_f"],
      "qg_c":q["qg_c"],"qd_c":q["qd_c"],"qs_c":q["qs_c"],
      "qgd_c":qgd,"qoss_c":_integrated_cds_charge(vds,p),
      "eoss_j":_eoss(max(vds,0.0),p),
      "body_diode_current_a":body_diode_current(-vds,temp,p)
    }
    if parasitics:
        l=_finite("stray_inductance_h",parasitics["stray_inductance_h"])
        slew=_finite("di_dt_a_per_s",parasitics["di_dt_a_per_s"])
        if l<0: raise ValueError("stray_inductance_h must be non-negative")
        result["peak_vds_proxy_v"]=vds+l*abs(slew)
    return result

def _score(metrics, targets):
    if not targets: return None
    terms=[]
    for key,spec in targets.items():
        if key not in metrics: raise ValueError(f"target metric not available: {key}")
        target=_finite(f"target {key}",spec["value"])
        weight=_finite(f"weight {key}",spec.get("weight",1.0))
        if weight<=0: raise ValueError(f"weight for {key} must be positive")
        scale=max(abs(target),1e-30)
        terms.append(weight*((metrics[key]-target)/scale)**2)
    return math.sqrt(sum(terms)/sum(_finite("weight",s.get("weight",1.0)) for s in targets.values()))

def analyze(config):
    if not isinstance(config,dict): raise ValueError("configuration must be an object")
    base=parameters(config.get("base_parameters"))
    op=config.get("operating_point")
    if not isinstance(op,dict) or not {"vgs_v","vds_v"}.issubset(op):
        raise ValueError("operating_point requires vgs_v and vds_v")
    parasitics=config.get("parasitics")
    baseline=evaluate_metrics(base,op,parasitics)
    sweeps=config.get("sweeps",{})
    if not isinstance(sweeps,dict): raise ValueError("sweeps must be an object")
    for name,values in sweeps.items():
        if name not in DEFAULTS: raise ValueError(f"unknown sweep parameter: {name}")
        if not isinstance(values,list) or not values: raise ValueError(f"sweep {name} needs a non-empty value list")
    # One-at-a-time effect isolates each parameter from the baseline.
    sensitivity={}
    for name,values in sweeps.items():
        candidates=[]
        for value in values:
            candidate=base.copy(); candidate[name]=_finite(name,value)
            candidate=parameters(candidate)
            metrics=evaluate_metrics(candidate,op,parasitics)
            changes={}
            for metric,base_value in baseline.items():
                delta=metrics[metric]-base_value
                changes[metric]={"absolute_change":delta,
                  "relative_change_pct":100*delta/max(abs(base_value),1e-30)}
            candidates.append({"value":candidate[name],"metrics":metrics,"changes":changes,
                               "target_score":_score(metrics,config.get("targets",{}))})
        sensitivity[name]={"baseline_value":base[name],"candidates":candidates,
          "max_relative_effect_pct":{metric:max(abs(c["changes"][metric]["relative_change_pct"]) for c in candidates)
                                     for metric in baseline}}
    # Full Cartesian candidate grid; all omitted parameters retain baseline values.
    names=list(sweeps)
    value_lists=[[_finite(n,v) for v in sweeps[n]] for n in names]
    count=math.prod(len(v) for v in value_lists) if value_lists else 1
    if count>MAX_CANDIDATES: raise ValueError(f"grid has {count} candidates; limit is {MAX_CANDIDATES}")
    grid=[]
    for values in itertools.product(*value_lists) if names else [()]:
        candidate=base.copy(); candidate.update(dict(zip(names,values)))
        candidate=parameters(candidate)
        metrics=evaluate_metrics(candidate,op,parasitics)
        grid.append({"parameters":{n:candidate[n] for n in names},"metrics":metrics,
                     "target_score":_score(metrics,config.get("targets",{}))})
    best=min((x for x in grid if x["target_score"] is not None),
             key=lambda x:x["target_score"],default=None)
    rankings={}
    for metric in baseline:
        rankings[metric]=sorted(
          [{"parameter":name,"max_relative_effect_pct":data["max_relative_effect_pct"][metric]}
           for name,data in sensitivity.items()],
          key=lambda x:x["max_relative_effect_pct"],reverse=True)
    return {"status":"analytical_parameter_sensitivity_candidate",
      "baseline_parameters":base,"operating_point":op,"baseline_metrics":baseline,
      "one_at_a_time_sensitivity":sensitivity,"metric_influence_rankings":rankings,
      "grid_candidate_count":len(grid),"grid_candidates":grid,
      "best_grid_candidate":best,
      "optimization_status":"best_candidate_by_user_targets_not_physical_optimization" if best else "sensitivity_only_no_targets",
      "limitations":["Analytical model only; no ngspice or measured waveform is executed by this tool.",
       "Eoss is a quasi-static integral of the candidate Cds(V) curve, not measured switching energy.",
       "peak_vds_proxy_v uses Vbus + Lstray*|di/dt| and omits damping, nonlinear commutation and circuit dynamics.",
       "Target-score minimization is limited to the supplied discrete grid and target metrics.",
       "A low target score does not establish calibration, identifiability, process feasibility or silicon accuracy."]}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config"); ap.add_argument("--out",default="pmos002_sensitivity_report.json")
    a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text())
    result=analyze(cfg)
    Path(a.out).write_text(json.dumps(result,indent=2)+"\\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("grid_candidates","one_at_a_time_sensitivity")},indent=2))
if __name__=="__main__": main()
