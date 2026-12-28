#!/usr/bin/env python3
"""Fit square-law DC candidates independently at each measured temperature."""
import argparse
import csv
import json
import math
from pathlib import Path
try:
    from .fit_dc_parameters import fit
except ImportError:  # direct script execution
    from fit_dc_parameters import fit

REQUIRED={"measurement_type","vgs_v","vds_v","id_a","temperature_c"}

def load_groups(path):
    groups={}
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or not REQUIRED.issubset(reader.fieldnames):
            raise ValueError("CSV requires measurement_type,vgs_v,vds_v,id_a,temperature_c")
        for line,row in enumerate(reader,2):
            try:
                kind=row["measurement_type"].strip().lower()
                vgs=float(row["vgs_v"]); vds=float(row["vds_v"])
                current=float(row["id_a"]); temp=float(row["temperature_c"])
            except (AttributeError,TypeError,ValueError) as exc:
                raise ValueError(f"Invalid numeric or text value on line {line}") from exc
            if kind not in ("transfer","output") or not all(math.isfinite(x) for x in (vgs,vds,current,temp)) or current<0:
                raise ValueError(f"Invalid measurement on line {line}")
            groups.setdefault(temp,[]).append({"type":kind,"vgs":vgs,"vds":vds,"id":current})
    if len(groups)<2: raise ValueError("At least two distinct temperatures are required")
    for temp,rows in groups.items():
        if len(rows)<6 or not any(r["type"]=="transfer" for r in rows) or not any(r["type"]=="output" for r in rows):
            raise ValueError(f"Temperature {temp:g} C needs >=6 rows including transfer and output data")
    return groups

def linear_trend(points):
    xs=[p[0] for p in points]; ys=[p[1] for p in points]
    xm=sum(xs)/len(xs); ym=sum(ys)/len(ys)
    denom=sum((x-xm)**2 for x in xs)
    if denom<=0: raise ValueError("Temperature points must be distinct")
    slope=sum((x-xm)*(y-ym) for x,y in points)/denom
    intercept=ym-slope*xm
    residual=sum((y-(intercept+slope*x))**2 for x,y in points)
    total=sum((y-ym)**2 for y in ys)
    r2=1.0 if total==0 and residual==0 else (0.0 if total==0 else 1-residual/total)
    return {"slope_per_c":slope,"intercept":intercept,"r_squared":r2}

def analyze(groups):
    fitted=[]
    for temp in sorted(groups):
        params,mse=fit(groups[temp])
        beta,vto,lam=params
        fitted.append({"temperature_c":temp,"vto_v":vto,"beta_a_per_v2":beta,
                       "lambda_per_v":lam,"current_rmse_a":math.sqrt(mse),
                       "sample_count":len(groups[temp])})
    vto=linear_trend([(p["temperature_c"],p["vto_v"]) for p in fitted])
    beta=linear_trend([(p["temperature_c"],p["beta_a_per_v2"]) for p in fitted])
    ref=fitted[0]
    beta_pct=100*beta["slope_per_c"]/ref["beta_a_per_v2"]
    return {"status":"TEMPERATURE_TREND_CANDIDATE_NOT_VDMOS_CALIBRATION",
            "method":"Independent square-law fits at each temperature, followed by ordinary least-squares linear trends.",
            "temperature_points":fitted,
            "trends":{"vto_v_per_c":vto["slope_per_c"],"vto_r_squared":vto["r_squared"],
                      "beta_a_per_v2_per_c":beta["slope_per_c"],
                      "beta_percent_per_c_relative_to_lowest_temperature":beta_pct,
                      "beta_r_squared":beta["r_squared"]},
            "limitations":[
                "Square-law parameters are empirical candidates and are not direct ngspice VDMOS parameter mappings.",
                "Temperature effects can be confounded by self-heating, series resistance, trapping and measurement drift.",
                "A linear trend is only an approximation over the measured temperature interval; do not extrapolate outside it.",
                "Use matched device, pulse width, gate drive, fixture and measurement conditions at every temperature.",
                "No automatic model-card update or device qualification is performed."]}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    ap.add_argument("--out",type=Path,default=Path("dc_temperature_report.json"))
    args=ap.parse_args()
    report=analyze(load_groups(args.csv))
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
