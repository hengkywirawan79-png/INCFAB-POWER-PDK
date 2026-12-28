#!/usr/bin/env python3
"""Align and compare independently exported PMOS-002 switching waveforms.

Alignment is a user-selected VGS threshold crossing, not hidden probe deskew.
The measured time grid is used over the common overlap after alignment.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path

REQ={"data_source","time_s","vds_v","id_a","vgs_v"}
def read_waveforms(path):
 groups={}
 with open(path,newline="",encoding="utf-8") as f:
  rd=csv.DictReader(f)
  if not rd.fieldnames or not REQ.issubset(rd.fieldnames):
   raise ValueError("CSV requires data_source,time_s,vds_v,id_a,vgs_v")
  for line,row in enumerate(rd,2):
   source=row["data_source"].strip().lower()
   if source not in ("ngspice","incfab"): raise ValueError(f"invalid data_source on line {line}")
   try: p={k:float(row[k]) for k in ("time_s","vds_v","id_a","vgs_v")}
   except (TypeError,ValueError): raise ValueError(f"invalid numeric sample on line {line}")
   if not all(math.isfinite(v) for v in p.values()): raise ValueError(f"non-finite sample on line {line}")
   groups.setdefault(source,[]).append(p)
 if set(groups)!={"ngspice","incfab"}: raise ValueError("need both ngspice and incfab traces")
 for source,pts in groups.items():
  if len(pts)<3: raise ValueError(f"{source} needs at least three samples")
  if any(b["time_s"]<=a["time_s"] for a,b in zip(pts,pts[1:])):
   raise ValueError(f"{source} times must be strictly increasing")
 return groups

def crossing_time(points,threshold):
 for a,b in zip(points,points[1:]):
  x,y=a["vgs_v"],b["vgs_v"]
  if (x-threshold)==0: return a["time_s"]
  if (x-threshold)*(y-threshold)<=0 and y!=x:
   f=(threshold-x)/(y-x)
   return a["time_s"]+f*(b["time_s"]-a["time_s"])
 raise ValueError("VGS alignment threshold crossing not found")

def interp(points,t,key):
 lo,hi=0,len(points)-1
 while hi-lo>1:
  mid=(lo+hi)//2
  if points[mid]["time_s"]<=t: lo=mid
  else: hi=mid
 a,b=points[lo],points[hi]
 f=(t-a["time_s"])/(b["time_s"]-a["time_s"])
 return a[key]+f*(b[key]-a[key])

def compare(groups,vgs_threshold_v):
 ng,inc=groups["ngspice"],groups["incfab"]
 tn,ti=crossing_time(ng,vgs_threshold_v),crossing_time(inc,vgs_threshold_v)
 shift=tn-ti
 start=max(ng[0]["time_s"],inc[0]["time_s"]+shift)
 end=min(ng[-1]["time_s"],inc[-1]["time_s"]+shift)
 grid=[p["time_s"] for p in ng if start<=p["time_s"]<=end]
 if len(grid)<3: raise ValueError("fewer than three common ngspice-grid samples after alignment")
 channels=("vds_v","id_a","vgs_v"); metrics={}
 for key in channels:
  errors=[interp(inc,t-shift,key)-interp(ng,t,key) for t in grid]
  ref=[interp(ng,t,key) for t in grid]
  rmse=math.sqrt(sum(x*x for x in errors)/len(errors))
  span=max(ref)-min(ref)
  metrics[key]={"rmse":rmse,"normalized_rmse":rmse/span if abs(span)>1e-30 else None,
                "max_abs_error":max(abs(x) for x in errors)}
 def energy(points,offset=0.0):
  return sum(0.5*(a["vds_v"]*a["id_a"]+b["vds_v"]*b["id_a"])*(b["time_s"]-a["time_s"])
             for a,b in zip(points,points[1:]))
 ng_window=[{"time_s":t,"vds_v":interp(ng,t,"vds_v"),"id_a":interp(ng,t,"id_a")} for t in grid]
 inc_window=[{"time_s":t,"vds_v":interp(inc,t-shift,"vds_v"),"id_a":interp(inc,t-shift,"id_a")} for t in grid]
 en,ei=energy(ng_window),energy(inc_window)
 return {"status":"aligned_waveform_correlation_not_model_validation",
  "alignment":{"method":"linear VGS threshold crossing","threshold_v":vgs_threshold_v,
               "ngspice_crossing_time_s":tn,"incfab_crossing_time_s":ti,
               "incfab_time_shift_s":shift,"common_window_s":[start,end],
               "grid_source":"ngspice samples within common overlap"},
  "waveform_metrics":metrics,
  "switching_energy":{"ngspice_signed_vds_id_integral_j":en,
                      "incfab_signed_vds_id_integral_j":ei,
                      "absolute_error_j":abs(ei-en),
                      "absolute_percentage_error":100*abs(ei-en)/abs(en) if abs(en)>1e-30 else None},
  "sample_count":len(grid),
  "limitations":["Threshold alignment is not probe deskew and may be ambiguous for ringing or multiple crossings.",
   "Linear interpolation uses ngspice sample times over the common overlap; bandwidth and solver-step effects remain.",
   "Signed VDS*ID integral is window-dependent and is not automatically standardized Eon/Eoff.",
   "This compares waveform exports only; it does not run ngspice or establish physical accuracy, parameter calibration or silicon validation."]}

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("csv")
 ap.add_argument("--vgs-threshold-v",type=float,required=True)
 ap.add_argument("--out",default="pmos002_ngspice_correlation.json")
 a=ap.parse_args()
 if not math.isfinite(a.vgs_threshold_v): ap.error("threshold must be finite")
 r=compare(read_waveforms(a.csv),a.vgs_threshold_v)
 Path(a.out).write_text(json.dumps(r,indent=2)+"\n"); print(json.dumps(r,indent=2))
if __name__=="__main__":main()
