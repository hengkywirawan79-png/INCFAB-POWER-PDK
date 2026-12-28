#!/usr/bin/env python3
"""Fit PMOS-002 nonlinear Cgd/Cds candidates to voltage-dependent capacitance data.

Fits C(V)=Cfloor+C0/(1+V/VJ)^M using deterministic bounded grid search.
Results are empirical candidates; measured terminal capacitance may combine
multiple physical capacitances and fixture effects.
"""
import argparse,csv,json,math
from pathlib import Path

def load_csv(path):
    rows=[]
    with open(path,newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        required={"curve","voltage_v","capacitance_f"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV requires curve, voltage_v, capacitance_f")
        for line,row in enumerate(reader,2):
            curve=(row["curve"] or "").strip().lower()
            if curve not in {"cgd","cds"}: continue
            try: v=float(row["voltage_v"]); c=float(row["capacitance_f"])
            except (TypeError,ValueError): raise ValueError(f"invalid numeric value at line {line}")
            if not math.isfinite(v) or not math.isfinite(c) or v<0 or c<=0:
                raise ValueError(f"invalid domain at line {line}")
            rows.append((curve,v,c))
    if not rows: raise ValueError("no supported cgd/cds curve rows")
    return rows

def fit_curve(points,bounds=None,grid_counts=None):
    if len(points)<4: raise ValueError("each curve needs at least four points")
    pts=sorted(points)
    if len({v for v,c in pts})<4: raise ValueError("each curve needs four unique voltage points")
    default_bounds={"floor_fraction":[0.0,0.8],"c0_multiplier":[0.2,2.0],
                    "vj_v":[0.05,100.0],"exponent":[0.2,2.5]}
    b=default_bounds.copy(); b.update(bounds or {})
    counts={"floor":9,"c0":13,"vj":35,"m":25}; counts.update(grid_counts or {})
    for k,(lo,hi) in b.items():
        if not isinstance(lo,(int,float)) or not isinstance(hi,(int,float)) or not math.isfinite(lo+hi) or lo<0 or hi<=lo:
            raise ValueError(f"invalid bounds for {k}")
    cmax=max(c for v,c in pts); cmin=min(c for v,c in pts)
    best=None
    # floor is fraction of min observed capacitance, c0 multiplier of max.
    floor_vals=[b["floor_fraction"][0]+i*(b["floor_fraction"][1]-b["floor_fraction"][0])/(counts["floor"]-1) for i in range(counts["floor"])]
    c0_vals=[b["c0_multiplier"][0]+i*(b["c0_multiplier"][1]-b["c0_multiplier"][0])/(counts["c0"]-1) for i in range(counts["c0"])]
    vj_vals=[math.exp(math.log(b["vj_v"][0])+i*(math.log(b["vj_v"][1])-math.log(b["vj_v"][0]))/(counts["vj"]-1)) for i in range(counts["vj"])]
    m_vals=[b["exponent"][0]+i*(b["exponent"][1]-b["exponent"][0])/(counts["m"]-1) for i in range(counts["m"])]
    if min(counts.values())<2: raise ValueError("each grid count must be >=2")
    for ff in floor_vals:
      floor=ff*cmin
      for mult in c0_vals:
       c0=mult*cmax
       for vj in vj_vals:
        for m in m_vals:
         pred=[floor+c0/(1+v/vj)**m for v,c in pts]
         # relative/log residual gives balanced emphasis across capacitance decade.
         errs=[math.log(pred_i/c) for pred_i,(_,c) in zip(pred,pts)]
         score=sum(e*e for e in errs)/len(errs)
         if best is None or score<best[0]: best=(score,floor,c0,vj,m)
    score,floor,c0,vj,m=best
    predicted=[floor+c0/(1+v/vj)**m for v,c in pts]
    rmse=math.sqrt(sum((a-c)**2 for a,(_,c) in zip(predicted,pts))/len(pts))
    return {"c_floor_f":floor,"c0_f":c0,"vj_v":vj,"exponent":m,
      "log_rmse":math.sqrt(score),"rmse_f":rmse,"sample_count":len(pts),
      "status":"EMPIRICAL_NONLINEAR_CAPACITANCE_CANDIDATE"}

def analyze(rows,config=None):
    config=config or {}
    result={"status":"PMOS002_CAPACITANCE_EXTRACTION_CANDIDATE","curves":{},
      "limitations":["Fit is empirical and not geometry-derived or silicon-qualified.",
      "Measured Cgd/Cds can be affected by fixture parasitics, bias configuration and terminal definitions.",
      "The fitting grid is bounded and discrete; fitted parameters may be correlated/non-identifiable.",
      "No model file is updated automatically. Confirm charge consistency and held-out voltage points."]}
    for curve in ("cgd","cds"):
      pts=[(v,c) for kind,v,c in rows if kind==curve]
      if pts: result["curves"][curve]=fit_curve(pts,config.get("bounds",{}),config.get("grid_counts",{}))
    if not result["curves"]: raise ValueError("CSV has no cgd or cds curve")
    return result

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("csv"); ap.add_argument("--config"); ap.add_argument("--out",default="pmos002_capacitance_fit.json")
    a=ap.parse_args(); cfg=json.loads(Path(a.config).read_text()) if a.config else {}
    report=analyze(load_csv(a.csv),cfg); Path(a.out).write_text(json.dumps(report,indent=2)+"\n"); print(json.dumps(report,indent=2))
if __name__=="__main__": main()
