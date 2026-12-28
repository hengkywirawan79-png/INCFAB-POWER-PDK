#!/usr/bin/env python3
"""Analyze explicitly windowed power-switching waveforms from measured CSV data."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

def read_waveforms(path):
    required={"event_id","event_type","time_s","vds_v","id_a","vgs_v"}
    groups=defaultdict(list)
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV requires event_id,event_type,time_s,vds_v,id_a,vgs_v")
        for line,row in enumerate(reader,2):
            try:
                event=row["event_id"].strip()
                kind=row["event_type"].strip().lower()
                vals=[float(row[k]) for k in ("time_s","vds_v","id_a","vgs_v")]
            except (AttributeError,TypeError,ValueError) as exc:
                raise ValueError(f"Invalid waveform row on line {line}") from exc
            if not event or kind not in ("turn_on","turn_off"):
                raise ValueError(f"Invalid event_id or event_type on line {line}")
            if not all(math.isfinite(v) for v in vals):
                raise ValueError(f"Non-finite waveform value on line {line}")
            groups[event].append({"event_type":kind,"time_s":vals[0],"vds_v":vals[1],"id_a":vals[2],"vgs_v":vals[3]})
    if not groups: raise ValueError("No waveform samples found")
    return groups

def analyze(groups):
    results=[]
    for event_id,rows in groups.items():
        kinds={r["event_type"] for r in rows}
        if len(kinds)!=1: raise ValueError(f"Event {event_id} has mixed event_type values")
        pts=sorted(rows,key=lambda r:r["time_s"])
        if len(pts)<3: raise ValueError(f"Event {event_id} needs at least three samples")
        if any(b["time_s"]<=a["time_s"] for a,b in zip(pts,pts[1:])):
            raise ValueError(f"Event {event_id} times must be strictly increasing")
        energy=0.0; dvdt=[]; didt=[]; dgdt=[]
        for a,b in zip(pts,pts[1:]):
            dt=b["time_s"]-a["time_s"]
            pa=a["vds_v"]*a["id_a"]; pb=b["vds_v"]*b["id_a"]
            energy += 0.5*(pa+pb)*dt
            dvdt.append((b["vds_v"]-a["vds_v"])/dt)
            didt.append((b["id_a"]-a["id_a"])/dt)
            dgdt.append((b["vgs_v"]-a["vgs_v"])/dt)
        results.append({
            "event_id":event_id,"event_type":next(iter(kinds)),
            "sample_count":len(pts),"window_s":[pts[0]["time_s"],pts[-1]["time_s"]],
            "signed_energy_j":energy,"positive_energy_j":max(0.0,energy),
            "peak_vds_v":max(p["vds_v"] for p in pts),
            "minimum_vds_v":min(p["vds_v"] for p in pts),
            "peak_abs_id_a":max(abs(p["id_a"]) for p in pts),
            "peak_vgs_v":max(p["vgs_v"] for p in pts),
            "max_abs_dvdt_v_per_s":max(abs(x) for x in dvdt),
            "max_abs_didt_a_per_s":max(abs(x) for x in didt),
            "max_abs_dvgdt_v_per_s":max(abs(x) for x in dgdt)})
    return {"status":"WINDOWED_SWITCHING_WAVEFORM_ANALYSIS_NOT_DEVICE_QUALIFICATION",
            "event_count":len(results),"events":results,
            "limitations":[
                "Energy is the trapezoidal integral of measured VDS*ID over the supplied window; it is not automatically standardized Eon/Eoff.",
                "Probe deskew, bandwidth, common-mode rejection, current-sensor delay and fixture parasitics are not corrected.",
                "The supplied window and sign conventions determine the reported energy; retain raw waveforms and acquisition metadata.",
                "Slew-rate maxima are sample-to-sample estimates and are sensitive to noise and sampling interval.",
                "No double-pulse test compliance, SOA, avalanche, thermal or reliability qualification is inferred."]}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    ap.add_argument("--out",type=Path,default=Path("switching_waveform_report.json"))
    args=ap.parse_args()
    report=analyze(read_waveforms(args.csv))
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
