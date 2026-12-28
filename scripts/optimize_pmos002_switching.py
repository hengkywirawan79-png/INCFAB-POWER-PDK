#!/usr/bin/env python3
"""Grid-search first-order PMOS-002 switching-loss tradeoffs; estimates only."""
import argparse,itertools,json,math
from pathlib import Path
BASE=("total_gate_charge_c","miller_charge_c","driver_resistance_ohm","internal_gate_resistance_ohm","drain_voltage_v")
SWEEPS=("drive_voltage_v","switching_frequency_hz","drain_current_a","external_gate_resistance_ohm")
LIMITS=("max_transition_time_s","max_gate_current_a","max_total_loss_w")
def optimize(cfg):
 for k in BASE+SWEEPS:
  if k not in cfg: raise ValueError("missing config key: "+k)
 for k in BASE:
  v=cfg[k]
  if not isinstance(v,(int,float)) or not math.isfinite(v) or v<=0: raise ValueError(k+" must be finite and positive")
 if cfg["miller_charge_c"]>cfg["total_gate_charge_c"]: raise ValueError("miller_charge_c cannot exceed total_gate_charge_c")
 for k in SWEEPS:
  vals=cfg[k]
  if not isinstance(vals,list) or not vals: raise ValueError(k+" must be a non-empty list")
  if any(not isinstance(v,(int,float)) or not math.isfinite(v) or v<0 or (k!="external_gate_resistance_ohm" and v==0) for v in vals):
   raise ValueError(k+" contains invalid sweep values")
 for k in LIMITS:
  if k in cfg and (not isinstance(cfg[k],(int,float)) or not math.isfinite(cfg[k]) or cfg[k]<=0): raise ValueError(k+" must be finite and positive")
 rows=[]
 for drive,freq,current,rg in itertools.product(*(cfg[k] for k in SWEEPS)):
  rtot=cfg["driver_resistance_ohm"]+cfg["internal_gate_resistance_ohm"]+rg
  ig=drive/rtot
  tgate=cfg["total_gate_charge_c"]/ig
  tmiller=cfg["miller_charge_c"]/ig
  # Approximate symmetric overlap transitions; deliberately conservative simplification.
  esw=cfg["drain_voltage_v"]*current*tmiller
  psw=esw*freq
  pgate=cfg["total_gate_charge_c"]*drive*freq
  total=psw+pgate
  row={"drive_voltage_v":drive,"switching_frequency_hz":freq,"drain_current_a":current,
       "external_gate_resistance_ohm":rg,"peak_gate_current_candidate_a":ig,
       "gate_charge_time_candidate_s":tgate,"miller_interval_candidate_s":tmiller,
       "switching_energy_candidate_j":esw,"switching_loss_candidate_w":psw,
       "gate_drive_loss_candidate_w":pgate,"combined_loss_candidate_w":total}
  reasons=[]
  for key,metric in (("max_transition_time_s","miller_interval_candidate_s"),("max_gate_current_a","peak_gate_current_candidate_a"),("max_total_loss_w","combined_loss_candidate_w")):
   if key in cfg and ((metric=="peak_gate_current_candidate_a" and row[metric]>cfg[key]) or (metric!="peak_gate_current_candidate_a" and row[metric]>cfg[key])): reasons.append(key)
  row["feasible"]=not reasons;row["constraint_violations"]=reasons
  rows.append(row)
 feasible=[r for r in rows if r["feasible"]]
 feasible.sort(key=lambda r:(r["combined_loss_candidate_w"],r["miller_interval_candidate_s"]))
 return {"status":"first_order_grid_search_candidate","combination_count":len(rows),
  "feasible_count":len(feasible),"best_candidate":feasible[0] if feasible else None,
  "ranking":"lowest estimated combined switching plus gate-drive loss; ties favor shorter Miller interval",
  "results":rows,
  "warning":"Analytical screening only. Uses constant peak gate current and a simplified linear-overlap estimate; no nonlinear Miller plateau, parasitic inductance, Coss, reverse recovery, deadtime, driver output curve, thermal coupling, EMI or SOA validation. No design is certified."}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("config_json");ap.add_argument("--out",default="pmos002_switching_optimization.json");a=ap.parse_args()
 r=optimize(json.loads(Path(a.config_json).read_text()));Path(a.out).write_text(json.dumps(r,indent=2)+"\n");print(json.dumps({k:v for k,v in r.items() if k!="results"}|{"results_preview":r["results"][:5]},indent=2))
if __name__=="__main__":main()
