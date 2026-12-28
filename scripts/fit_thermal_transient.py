#!/usr/bin/env python3
"""Extract a one-pole transient thermal impedance candidate from heating data."""
import argparse
import csv
import json
import math
from pathlib import Path

def load(path):
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        required={"time_s","temperature_rise_c","power_w"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV requires time_s,temperature_rise_c,power_w")
        rows=[]
        for n,r in enumerate(reader,2):
            try:
                t=float(r["time_s"]); rise=float(r["temperature_rise_c"]); p=float(r["power_w"])
            except (TypeError,ValueError) as exc:
                raise ValueError(f"Invalid numeric value on line {n}") from exc
            if not all(math.isfinite(x) for x in (t,rise,p)):
                raise ValueError(f"Non-finite value on line {n}")
            rows.append((t,rise,p))
    return rows

def fit(rows):
    if len(rows)<4: raise ValueError("At least four transient samples are required")
    rows=sorted(rows)
    if rows[0][0]<0 or any(b[0]<=a[0] for a,b in zip(rows,rows[1:])):
        raise ValueError("time_s must be non-negative and strictly increasing")
    powers={round(p,12) for _,_,p in rows}
    if len(powers)!=1 or next(iter(powers))<=0:
        raise ValueError("This one-pole extraction requires constant positive heating power")
    power=next(iter(powers))
    if any(rise<0 for _,rise,_ in rows):
        raise ValueError("temperature_rise_c must be non-negative")
    pts=[(t,rise/power) for t,rise,_ in rows]
    best=None
    # Search tau logarithmically over a broad range relative to acquisition span.
    span=rows[-1][0]-rows[0][0]
    if span<=0: raise ValueError("Transient time span must be positive")
    for i in range(800):
        tau=span*(10**(-3+6*i/799))
        factors=[1-math.exp(-t/tau) for t,_ in pts]
        denom=sum(f*f for f in factors)
        if denom==0: continue
        rth=sum(z*f for (_,z),f in zip(pts,factors))/denom
        if rth<=0: continue
        errors=[z-rth*f for (_,z),f in zip(pts,factors)]
        rmse=math.sqrt(sum(e*e for e in errors)/len(errors))
        if best is None or rmse<best[0]: best=(rmse,rth,tau)
    if best is None: raise ValueError("Unable to fit thermal transient")
    rmse,rth,tau=best
    return {"status":"ONE_POLE_THERMAL_CANDIDATE_NOT_QUALIFIED",
            "thermal_resistance_c_per_w":rth,
            "thermal_time_constant_s":tau,
            "thermal_capacitance_j_per_c":tau/rth,
            "zth_rmse_c_per_w":rmse,
            "sample_count":len(rows),"heating_power_w":power,
            "limitations":[
                "Single-pole Foster approximation only; real packages commonly require multiple thermal time constants.",
                "Constant power heating is assumed; sensor delay, interface resistance and boundary conditions are not de-embedded.",
                "Do not infer transient SOA or junction temperature limits from this fit alone.",
                "Use calibrated temperature sensing and documented mounting/cooling conditions.",
                "This output is not a qualified thermal model or a safety rating."]}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    ap.add_argument("--out",type=Path,default=Path("thermal_fit_report.json"))
    args=ap.parse_args()
    report=fit(load(args.csv))
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
