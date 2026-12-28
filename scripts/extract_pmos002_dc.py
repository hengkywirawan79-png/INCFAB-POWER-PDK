#!/usr/bin/env python3
"""Bounded grid extraction of PMOS-002 DC parameters from measured CSV data.

This estimates VTH, beta and drift resistance against measured DC points using
the analytical candidate model. It is a transparent extraction scaffold, not
a replacement for ngspice compact-model calibration.
"""
from __future__ import annotations
import argparse, csv, itertools, json, math
from pathlib import Path
from model_pmos002 import DEFAULTS, parameters, drain_current

REQUIRED = ("vgs_v", "vds_v", "temp_c", "id_measured_a")
FIT_PARAMETERS = ("vth_ref_v", "beta_ref_a_per_v2", "r_drift_ohm")
MAX_CANDIDATES = 50000

def load_measurements(path):
    rows=[]
    with open(path, newline="") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or not set(REQUIRED).issubset(reader.fieldnames):
            raise ValueError("CSV requires columns: "+", ".join(REQUIRED))
        for n,row in enumerate(reader, start=2):
            try: vals={k:float(row[k]) for k in REQUIRED}
            except (TypeError,ValueError): raise ValueError(f"invalid numeric value on CSV row {n}")
            if not all(math.isfinite(v) for v in vals.values()):
                raise ValueError(f"non-finite value on CSV row {n}")
            if vals["vds_v"] < 0 or vals["id_measured_a"] < 0 or vals["temp_c"] <= -273.15:
                raise ValueError(f"invalid physical-domain value on CSV row {n}")
            rows.append(vals)
    if len(rows)<3: raise ValueError("at least three measured DC points are required")
    if max(r["id_measured_a"] for r in rows) <= 0:
        raise ValueError("at least one measured drain current must be positive")
    return rows

def _rmse(rows,p):
    errors=[drain_current(r["vgs_v"],r["vds_v"],r["temp_c"],p)-r["id_measured_a"] for r in rows]
    rmse=math.sqrt(sum(e*e for e in errors)/len(errors))
    scale=max(max(r["id_measured_a"] for r in rows),1e-12)
    return {"rmse_a":rmse,"normalized_rmse_pct":100*rmse/scale,
            "max_abs_error_a":max(abs(e) for e in errors)}

def extract(rows, config):
    base=parameters(config.get("base_parameters"))
    grids=config.get("parameter_grid")
    if not isinstance(grids,dict) or not grids: raise ValueError("parameter_grid must be a non-empty object")
    names=list(grids)
    for name in names:
        if name not in FIT_PARAMETERS: raise ValueError(f"unsupported fitted parameter: {name}")
        if not isinstance(grids[name],list) or not grids[name]: raise ValueError(f"grid for {name} must be non-empty")
        for v in grids[name]:
            if not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError(f"grid {name} contains non-finite value")
    count=math.prod(len(grids[n]) for n in names)
    if count>MAX_CANDIDATES: raise ValueError(f"candidate grid exceeds {MAX_CANDIDATES}")
    candidates=[]
    for vals in itertools.product(*(grids[n] for n in names)):
        p=base.copy(); p.update(dict(zip(names,vals))); p=parameters(p)
        score=_rmse(rows,p)
        candidates.append({"parameters":{n:p[n] for n in names},**score})
    candidates.sort(key=lambda x:x["rmse_a"])
    best=candidates[0]
    # Profile-grid range: candidates within configured fractional RMSE tolerance.
    tolerance=config.get("profile_tolerance_fraction",0.05)
    if not isinstance(tolerance,(int,float)) or not math.isfinite(tolerance) or tolerance<0:
        raise ValueError("profile_tolerance_fraction must be finite and non-negative")
    cutoff=best["rmse_a"]+max(best["rmse_a"],1e-12)*tolerance
    accepted=[c for c in candidates if c["rmse_a"]<=cutoff]
    profile={}
    for name in names:
        vals=[c["parameters"][name] for c in accepted]
        profile[name]={"min_within_profile":min(vals),"max_within_profile":max(vals),
                       "grid_points_within_profile":len(set(vals))}
    return {"status":"measured_dc_grid_extraction_candidate","measurement_count":len(rows),
      "candidate_count":len(candidates),"fitted_parameters":best["parameters"],
      "fit_metrics":{k:best[k] for k in ("rmse_a","normalized_rmse_pct","max_abs_error_a")},
      "profile_grid_sensitivity":profile,"profile_tolerance_fraction":tolerance,
      "interpretation":"Profile ranges describe only this discrete grid; they are not statistical confidence intervals.",
      "top_candidates":candidates[:min(20,len(candidates))],
      "limitations":["Uses the PMOS-002 analytical DC surrogate, not the ngspice behavioral subcircuit.",
       "Only VTH, beta and drift resistance are fitted; temperature coefficients and capacitances remain fixed.",
       "Grid resolution and bounds limit the result; correlated parameters may not be identifiable.",
       "Use traceable measured data and validate on held-out curves and temperatures.",
       "No model card is automatically modified; no silicon accuracy or qualification is implied."]}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("measurements"); ap.add_argument("config")
    ap.add_argument("--out",default="pmos002_dc_extraction.json")
    a=ap.parse_args()
    result=extract(load_measurements(a.measurements),json.loads(Path(a.config).read_text()))
    Path(a.out).write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="top_candidates"},indent=2))
if __name__=="__main__": main()
