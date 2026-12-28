#!/usr/bin/env python3
"""First-order PMOS-002 package parasitic screening calculator."""
import argparse,json,math
from pathlib import Path
REQUIRED=("bus_voltage_v","drain_current_a","drain_current_slew_a_per_s","gate_current_a","gate_current_slew_a_per_s","gate_drive_voltage_v","packages")
FIELDS=("drain_resistance_ohm","source_resistance_ohm","gate_resistance_ohm","drain_inductance_h","source_inductance_h","gate_inductance_h")
def positive(x,name,allow_zero=False):
 if not isinstance(x,(int,float)) or not math.isfinite(x) or (x<0 if allow_zero else x<=0): raise ValueError(name+" must be finite and "+("non-negative" if allow_zero else "positive"))
def analyze(cfg):
 for k in REQUIRED:
  if k not in cfg: raise ValueError("missing config key: "+k)
 for k in REQUIRED[:-1]: positive(cfg[k],k, k in ("drain_current_slew_a_per_s","gate_current_slew_a_per_s"))
 if not isinstance(cfg["packages"],list) or not cfg["packages"]: raise ValueError("packages must be a non-empty list")
 rows=[]
 for p in cfg["packages"]:
  if not isinstance(p,dict) or not p.get("name"): raise ValueError("each package requires a name")
  for k in FIELDS:
   if k not in p: raise ValueError("package missing "+k)
   positive(p[k],k,True)
  rd,rs,rg=(p["drain_resistance_ohm"],p["source_resistance_ohm"],p["gate_resistance_ohm"])
  ld,ls,lg=(p["drain_inductance_h"],p["source_inductance_h"],p["gate_inductance_h"])
  i,di=cfg["drain_current_a"],cfg["drain_current_slew_a_per_s"]
  ig,dig=cfg["gate_current_a"],cfg["gate_current_slew_a_per_s"]
  drain_l=ld*di; source_l=ls*di; gate_l=lg*dig
  rows.append({"package":p["name"],"drain_resistive_drop_v":rd*i,
   "source_resistive_drop_v":rs*i,"drain_inductive_overshoot_candidate_v":drain_l,
   "source_inductive_bounce_candidate_v":source_l,
   "estimated_peak_vds_v":cfg["bus_voltage_v"]+rd*i+drain_l,
   "effective_gate_drive_candidate_v":cfg["gate_drive_voltage_v"]-rs*i-source_l-rg*ig-gate_l,
   "gate_resistive_drop_v":rg*ig,"gate_inductive_kick_candidate_v":gate_l,
   "drain_package_conduction_loss_w":rd*i*i,"source_package_conduction_loss_w":rs*i*i,
   "gate_package_conduction_loss_w":rg*ig*ig,
   "drain_inductive_energy_j":0.5*ld*i*i,"source_inductive_energy_j":0.5*ls*i*i,
   "gate_inductive_energy_j":0.5*lg*ig*ig})
 return {"status":"first_order_package_parasitic_screen","results":rows,
  "warning":"L*di/dt and I*R estimates only. Sign and peak waveform depend on topology, current direction, commutation loop and measurement reference. No mutual inductance, frequency-dependent impedance, skin/proximity effects, PCB layout, nonlinear device capacitance, avalanche clamp or thermal network. Not a voltage rating or SOA determination."}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("config_json");ap.add_argument("--out",default="pmos002_package_parasitics.json");a=ap.parse_args()
 r=analyze(json.loads(Path(a.config_json).read_text()));Path(a.out).write_text(json.dumps(r,indent=2)+"\n");print(json.dumps(r,indent=2))
if __name__=="__main__":main()
