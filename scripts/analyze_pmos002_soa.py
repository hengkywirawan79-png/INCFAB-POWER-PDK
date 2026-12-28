#!/usr/bin/env python3
"""Experimental waveform SOA/avalanche screening; not a device rating tool."""
import argparse,csv,json,math
from pathlib import Path

REQUIRED=("time_s","vds_v","id_a")
def analyze(rows,limits):
 if not rows: raise ValueError("waveform has no rows")
 allowed={"vds_limit_v","id_limit_a","power_limit_w","energy_limit_j","temp_limit_c","avalanche_voltage_v"}
 unknown=set(limits)-allowed
 if unknown: raise ValueError("unknown limits: "+", ".join(sorted(unknown)))
 for k,v in limits.items():
  if not math.isfinite(v) or v<=0: raise ValueError(k+" must be finite and positive")
 parsed=[]
 for n,row in enumerate(rows,1):
  try: t,v,i=float(row["time_s"]),float(row["vds_v"]),float(row["id_a"])
  except (KeyError,TypeError,ValueError): raise ValueError(f"row {n} requires numeric time_s, vds_v, id_a")
  if not all(math.isfinite(x) for x in (t,v,i)): raise ValueError(f"row {n} has non-finite data")
  if i<0: raise ValueError(f"row {n} id_a must be non-negative for this screening convention")
  temp=float(row["temp_c"]) if row.get("temp_c") not in (None,"") else None
  if temp is not None and not math.isfinite(temp): raise ValueError(f"row {n} temp_c is non-finite")
  parsed.append({"time_s":t,"vds_v":v,"id_a":i,"power_w":max(0.0,v)*i,"temp_c":temp})
 if any(parsed[k]["time_s"]<=parsed[k-1]["time_s"] for k in range(1,len(parsed))):
  raise ValueError("time_s must be strictly increasing")
 energy=0.0
 for a,b in zip(parsed,parsed[1:]):
  energy+=0.5*(a["power_w"]+b["power_w"])*(b["time_s"]-a["time_s"])
 peakv=max(r["vds_v"] for r in parsed); peaki=max(r["id_a"] for r in parsed); peakp=max(r["power_w"] for r in parsed)
 temps=[r["temp_c"] for r in parsed if r["temp_c"] is not None]
 avalanche_v=limits.get("avalanche_voltage_v")
 avalanche_energy=0.0
 if avalanche_v is not None:
  for a,b in zip(parsed,parsed[1:]):
   pa=max(0.0,a["vds_v"]-avalanche_v)*a["id_a"]
   pb=max(0.0,b["vds_v"]-avalanche_v)*b["id_a"]
   avalanche_energy+=0.5*(pa+pb)*(b["time_s"]-a["time_s"])
 metrics={"peak_vds_v":peakv,"peak_id_a":peaki,"peak_power_w":peakp,"integrated_vds_id_energy_j":energy}
 if temps: metrics["peak_temp_c"]=max(temps)
 if avalanche_v is not None: metrics["avalanche_excess_energy_candidate_j"]=avalanche_energy
 checks=[]
 for key,metric in (("vds_limit_v","peak_vds_v"),("id_limit_a","peak_id_a"),("power_limit_w","peak_power_w"),("energy_limit_j","integrated_vds_id_energy_j"),("temp_limit_c","peak_temp_c")):
  if key in limits:
   if metric not in metrics: checks.append({"limit":key,"status":"not_evaluable","reason":"waveform lacks temp_c"})
   else: checks.append({"limit":key,"status":"exceeds_candidate_limit" if metrics[metric]>limits[key] else "within_candidate_limit","observed":metrics[metric],"threshold":limits[key]})
 return {"status":"screening_only_unqualified","metrics":metrics,"checks":checks,"point_count":len(parsed),
         "warning":"Candidate limit comparison only; no pulse-width SOA, transient thermal impedance, avalanche qualification, parasitic or measurement uncertainty validation."}
def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("waveform_csv"); ap.add_argument("limits_json"); ap.add_argument("--out",default="pmos002_soa_screen.json"); a=ap.parse_args()
 with open(a.waveform_csv,newline="") as f: rows=list(csv.DictReader(f))
 limits=json.loads(Path(a.limits_json).read_text())
 result=analyze(rows,limits); Path(a.out).write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2))
if __name__=="__main__":main()
