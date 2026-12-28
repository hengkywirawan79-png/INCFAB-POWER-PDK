#!/usr/bin/env python3
"""Extract phenomenological body-diode reverse-recovery metrics from measured traces.

Input current is positive magnitude in the recovery direction. Outputs Qrr by
integral and a log-linear exponential tail candidate; this is not carrier physics.
"""
import argparse,csv,json,math
from pathlib import Path

def load_csv(path):
 groups={}
 with open(path,newline="",encoding="utf-8") as f:
  reader=csv.DictReader(f)
  req={"event_id","temperature_c","time_s","reverse_current_a"}
  if not reader.fieldnames or not req.issubset(reader.fieldnames):
   raise ValueError("CSV requires event_id,temperature_c,time_s,reverse_current_a")
  for line,row in enumerate(reader,2):
   try: eid=row["event_id"].strip(); temp=float(row["temperature_c"]); t=float(row["time_s"]); i=float(row["reverse_current_a"])
   except (ValueError,AttributeError): raise ValueError(f"invalid value at row {line}")
   if not eid or not all(math.isfinite(x) for x in (temp,t,i)) or temp<=-273.15 or i<0:
    raise ValueError(f"invalid domain at row {line}")
   groups.setdefault(eid,{"temperature_c":temp,"points":[]})
   if abs(groups[eid]["temperature_c"]-temp)>1e-6: raise ValueError(f"event {eid} has mixed temperatures")
   groups[eid]["points"].append((t,i))
 for eid,g in groups.items():
  g["points"].sort()
  ts=[x[0] for x in g["points"]]
  if len(ts)<4 or len(set(ts))!=len(ts): raise ValueError(f"event {eid} needs >=4 unique ordered samples")
 return groups

def analyze_event(points,temp):
 pts=sorted(points); ts=[t for t,i in pts]; currents=[i for t,i in pts]
 if len(pts)<4 or len(set(ts))!=len(ts): raise ValueError("event needs at least four unique time samples")
 if any(not math.isfinite(t+i) or i<0 for t,i in pts): raise ValueError("time/current must be finite and current non-negative")
 peak=max(currents); ip=currents.index(peak); tpeak=ts[ip]
 qrr=sum(0.5*(currents[k]+currents[k+1])*(ts[k+1]-ts[k]) for k in range(len(pts)-1))
 # Fit exponential tail on positive samples after peak: ln(I)=intercept - (t-tpeak)/tau.
 tail=[(t-tpeak,math.log(i)) for t,i in pts[ip+1:] if i>0]
 tau=None; fit_rmse=None
 if len(tail)>=3:
  xs=[x for x,y in tail]; ys=[y for x,y in tail]; xm=sum(xs)/len(xs); ym=sum(ys)/len(ys)
  den=sum((x-xm)**2 for x in xs)
  if den>0:
   slope=sum((x-xm)*(y-ym) for x,y in tail)/den
   if slope<0:
    tau=-1/slope; fit_rmse=math.sqrt(sum((y-(ym+slope*(x-xm)))**2 for x,y in tail)/len(tail))
 end=next((t for t,i in pts[ip+1:] if i<=max(peak*0.01,1e-15)),None)
 return {"temperature_c":temp,"sample_count":len(pts),"peak_reverse_current_a":peak,
  "time_to_peak_s":tpeak-ts[0],"qrr_c":qrr,"recovery_tail_tau_s":tau,
  "log_tail_fit_rmse":fit_rmse,"recovery_time_to_1pct_s":(end-tpeak) if end is not None else None,
  "status":"PHENOMENOLOGICAL_RECOVERY_METRICS"}

def analyze(groups):
 events={eid:analyze_event(g["points"],g["temperature_c"]) for eid,g in groups.items()}
 temps=sorted(set(round(r["temperature_c"],6) for r in events.values()))
 trends={}
 for metric in ("qrr_c","peak_reverse_current_a","recovery_tail_tau_s"):
  valid=[r for r in events.values() if r[metric] is not None]
  if len(valid)>=2 and len({round(r["temperature_c"],6) for r in valid})>=2:
   x=[r["temperature_c"] for r in valid]; y=[r[metric] for r in valid]; xm=sum(x)/len(x); ym=sum(y)/len(y)
   den=sum((v-xm)**2 for v in x)
   trends[metric]={"linear_slope_per_c":sum((a-xm)*(b-ym) for a,b in zip(x,y))/den,
                   "temperature_count":len(set(round(v,6) for v in x))}
 return {"status":"PMOS002_REVERSE_RECOVERY_EXTRACTION_CANDIDATE","events":events,
  "temperature_trends":trends,"limitations":["Qrr is integrated from the captured window; baseline offsets and instrument bandwidth affect it.",
  "Exponential tail fit is phenomenological and applies only to positive samples after the peak.",
  "This does not identify stored carrier density, lifetime, temperature-dependent semiconductor physics, or uniquely map to the existing one-state simulator.",
  "Use consistent forward current, commutation slew, reverse voltage, temperature, fixture and capture window; report raw data and uncertainty."]}

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("csv"); ap.add_argument("--out",default="pmos002_reverse_recovery_report.json")
 a=ap.parse_args(); report=analyze(load_csv(Path(a.csv))); Path(a.out).write_text(json.dumps(report,indent=2)+"\n"); print(json.dumps(report,indent=2))
if __name__=="__main__": main()
