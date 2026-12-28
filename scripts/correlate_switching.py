#!/usr/bin/env python3
"""Compare paired measured and simulated switching transition waveforms.

Pairs are matched by condition_id, event_id and event_type. Energy and waveform
metrics are independently integrated over each explicitly supplied time window.
No deskew, interpolation, filtering or parasitic de-embedding is performed.
"""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

REQUIRED={"condition_id","event_id","event_type","data_source","time_s","vds_v","id_a","vgs_v"}

def read_pairs(path):
    groups=defaultdict(list)
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or not REQUIRED.issubset(reader.fieldnames):
            raise ValueError("CSV requires condition_id,event_id,event_type,data_source,time_s,vds_v,id_a,vgs_v")
        for line,row in enumerate(reader,2):
            try:
                condition=row["condition_id"].strip()
                event=row["event_id"].strip()
                kind=row["event_type"].strip().lower()
                source=row["data_source"].strip().lower()
                vals=[float(row[k]) for k in ("time_s","vds_v","id_a","vgs_v")]
            except (AttributeError,TypeError,ValueError) as exc:
                raise ValueError(f"Invalid row {line}") from exc
            if not condition or not event or kind not in ("turn_on","turn_off") or source not in ("measured","simulated"):
                raise ValueError(f"Invalid identifiers/type/source on line {line}")
            if not all(math.isfinite(v) for v in vals):
                raise ValueError(f"Non-finite waveform value on line {line}")
            key=(condition,event,kind,source)
            groups[key].append({"time_s":vals[0],"vds_v":vals[1],"id_a":vals[2],"vgs_v":vals[3]})
    if not groups: raise ValueError("No waveform samples found")
    return groups

def metrics(rows):
    if len(rows)<3: raise ValueError("Each waveform needs at least three samples")
    pts=list(rows)
    if any(b["time_s"]<=a["time_s"] for a,b in zip(pts,pts[1:])):
        raise ValueError("Waveform time samples must be strictly increasing in input order")
    energy=0.0; dvdt=[]; didt=[]; dgdt=[]
    for a,b in zip(pts,pts[1:]):
        dt=b["time_s"]-a["time_s"]
        energy+=0.5*(a["vds_v"]*a["id_a"]+b["vds_v"]*b["id_a"])*dt
        dvdt.append((b["vds_v"]-a["vds_v"])/dt)
        didt.append((b["id_a"]-a["id_a"])/dt)
        dgdt.append((b["vgs_v"]-a["vgs_v"])/dt)
    return {"signed_energy_j":energy,
            "peak_vds_v":max(p["vds_v"] for p in pts),
            "peak_abs_id_a":max(abs(p["id_a"]) for p in pts),
            "peak_vgs_v":max(p["vgs_v"] for p in pts),
            "max_abs_dvdt_v_per_s":max(map(abs,dvdt)),
            "max_abs_didt_a_per_s":max(map(abs,didt)),
            "max_abs_dvgdt_v_per_s":max(map(abs,dgdt)),
            "window_s":[pts[0]["time_s"],pts[-1]["time_s"]],
            "sample_count":len(pts)}

def error_pct(sim,meas):
    if abs(meas)<1e-30: return None
    return 100.0*abs(sim-meas)/abs(meas)

def correlate(groups):
    paired=defaultdict(dict)
    for (condition,event,kind,source),rows in groups.items():
        paired[(condition,event,kind)][source]=metrics(rows)
    comparisons=[]
    for (condition,event,kind),sources in sorted(paired.items()):
        if set(sources)!={"measured","simulated"}:
            raise ValueError(f"Missing measured/simulated pair for {condition}/{event}/{kind}")
        m=sources["measured"]; s=sources["simulated"]
        names=("signed_energy_j","peak_vds_v","peak_abs_id_a","peak_vgs_v",
               "max_abs_dvdt_v_per_s","max_abs_didt_a_per_s","max_abs_dvgdt_v_per_s")
        comparisons.append({"condition_id":condition,"event_id":event,"event_type":kind,
            "measured":m,"simulated":s,
            "absolute_error":{n:abs(s[n]-m[n]) for n in names},
            "absolute_percentage_error":{n:error_pct(s[n],m[n]) for n in names}})
    return {"status":"PAIRED_SWITCHING_CORRELATION_NOT_DEVICE_QUALIFICATION",
            "pair_count":len(comparisons),"comparisons":comparisons,
            "limitations":[
                "Measured and simulated data must use identical documented test conditions, polarity, time window and event definition.",
                "Samples are not time-aligned, interpolated, filtered or deskewed by this tool.",
                "Energy is a signed trapezoidal integral of VDS*ID over the supplied window; it is not automatically standardized Eon/Eoff.",
                "Percentage error is null when the measured reference magnitude is effectively zero.",
                "No probe de-embedding, parasitic extraction, parameter fitting, SOA assessment or device qualification is performed."]}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    ap.add_argument("--out",type=Path,default=Path("switching_correlation_report.json"))
    args=ap.parse_args()
    report=correlate(read_pairs(args.csv))
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
