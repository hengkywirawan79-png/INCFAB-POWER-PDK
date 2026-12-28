#!/usr/bin/env python3
"""Build a transparent model-validation scorecard from paired scalar observations.

CSV columns: metric,condition_id,measured,simulated,unit.
This tool computes error statistics; it does not decide device qualification.
"""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

REQUIRED={"metric","condition_id","measured","simulated","unit"}

def read_observations(path):
    groups=defaultdict(list)
    with path.open(newline="",encoding="utf-8") as stream:
        reader=csv.DictReader(stream)
        if not reader.fieldnames or not REQUIRED.issubset(reader.fieldnames):
            raise ValueError("CSV requires metric,condition_id,measured,simulated,unit")
        seen=set()
        for line,row in enumerate(reader,2):
            metric=row["metric"].strip()
            condition=row["condition_id"].strip()
            unit=row["unit"].strip()
            try:
                measured=float(row["measured"]); simulated=float(row["simulated"])
            except (TypeError,ValueError) as exc:
                raise ValueError(f"Invalid numeric value on line {line}") from exc
            if not metric or not condition or not unit:
                raise ValueError(f"Empty identifier or unit on line {line}")
            if not math.isfinite(measured) or not math.isfinite(simulated):
                raise ValueError(f"Non-finite value on line {line}")
            key=(metric,condition)
            if key in seen:
                raise ValueError(f"Duplicate metric/condition pair on line {line}: {key}")
            seen.add(key)
            groups[metric].append((condition,measured,simulated,unit))
    if not groups:
        raise ValueError("No observations found")
    return groups

def score(groups,max_nrmse_pct=None):
    metrics={}
    for name,rows in sorted(groups.items()):
        units={r[3] for r in rows}
        if len(units)!=1:
            raise ValueError(f"Metric {name} mixes units")
        errors=[sim-meas for _,meas,sim,_ in rows]
        abs_errors=[abs(e) for e in errors]
        rmse=math.sqrt(sum(e*e for e in errors)/len(errors))
        measured=[r[1] for r in rows]
        span=max(measured)-min(measured)
        nrmse_pct=(100.0*rmse/span) if span>0 else None
        pct=[100.0*abs(e)/abs(m) for e, m in zip(errors,measured) if abs(m)>1e-30]
        result={"unit":next(iter(units)),"sample_count":len(rows),
                "conditions":[r[0] for r in rows],
                "mae":sum(abs_errors)/len(abs_errors),"rmse":rmse,
                "max_absolute_error":max(abs_errors),
                "mean_absolute_percentage_error":sum(pct)/len(pct) if pct else None,
                "nrmse_percent_of_measured_span":nrmse_pct}
        if max_nrmse_pct is not None:
            result["threshold_percent"]=max_nrmse_pct
            result["threshold_status"]=("PASS" if nrmse_pct is not None and nrmse_pct<=max_nrmse_pct+1e-12 else "FAIL_OR_UNDEFINED")
        metrics[name]=result
    threshold_applied=max_nrmse_pct is not None
    all_pass=threshold_applied and all(v.get("threshold_status")=="PASS" for v in metrics.values())
    return {"status":"NUMERIC_THRESHOLD_PASS_REQUIRES_ENGINEERING_REVIEW" if all_pass else
            ("THRESHOLD_FAILED_OR_UNDEFINED" if threshold_applied else "REVIEW_REQUIRED_NO_THRESHOLD"),
            "threshold_applied":threshold_applied,"metrics":metrics,
            "limitations":[
                "Only paired scalar observations are compared; matching condition IDs must represent equivalent physical test conditions.",
                "NRMSE is normalized by the measured-value span and is undefined for a zero-span metric.",
                "MAPE excludes measured values whose magnitude is effectively zero.",
                "No waveform alignment, uncertainty propagation, weighting, parameter fitting or automatic model-card update is performed.",
                "A numerical threshold pass is not device qualification, SOA validation, reliability approval or fabrication readiness."]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv",type=Path)
    parser.add_argument("--out",type=Path,default=Path("model_validation_scorecard.json"))
    parser.add_argument("--max-nrmse-pct",type=float,default=None,
                        help="optional reviewed maximum NRMSE percentage")
    args=parser.parse_args()
    if args.max_nrmse_pct is not None and (not math.isfinite(args.max_nrmse_pct) or args.max_nrmse_pct<0):
        parser.error("--max-nrmse-pct must be finite and non-negative")
    report=score(read_observations(args.csv),args.max_nrmse_pct)
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
