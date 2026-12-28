#!/usr/bin/env python3
"""First-order gate-driver co-design sweep; estimates only, not SPICE/measurement."""
import argparse,json,math
from pathlib import Path
REQ=("drive_voltage_v","total_gate_charge_c","miller_charge_c","driver_resistance_ohm","internal_gate_resistance_ohm","switching_frequency_hz","drain_voltage_v","drain_current_a","external_gate_resistance_sweep_ohm")
def analyze(cfg):
 missing=set(REQ)-set(cfg)
 if missing: raise ValueError("missing config keys: "+", ".join(sorted(missing)))
 for k in REQ[:-1]:
  v=cfg[k]
  if not isinstance(v,(int,float)) or not math.isfinite(v) or v<=0: raise ValueError(k+" must be finite and positive")
 qg,qgd=cfg["total_gate_charge_c"],cfg["miller_charge_c"]
 if qgd>qg: raise ValueError("miller_charge_c must not exceed total_gate_charge_c")
 sweep=cfg["external_gate_resistance_sweep_ohm"]
 if not isinstance(sweep,list) or not sweep: raise ValueError("external gate resistance sweep must be a non-empty list")
 rows=[]
 for rg in sweep:
  if not isinstance(rg,(int,float)) or not math.isfinite(rg) or rg<0: raise ValueError("external gate resistance values must be finite and non-negative")
  rtot=cfg["driver_resistance_ohm"]+cfg["internal_gate_resistance_ohm"]+rg
  ipeak=cfg["drive_voltage_v"]/rtot
  # Charge/current approximation assumes the peak current persists through gate-charge intervals.
  tcharge=qg/ipeak
  tmiller=qgd/ipeak
  tr=tf=tmiller
  esw=0.5*cfg["drain_voltage_v"]*cfg["drain_current_a"]*(tr+tf)
  f=cfg["switching_frequency_hz"]; vdrive=cfg["drive_voltage_v"]
  pdrive=qg*vdrive*f
  ptotal=esw*f+pdrive
  rows.append({"external_gate_resistance_ohm":rg,"total_gate_path_resistance_ohm":rtot,
   "peak_gate_current_candidate_a":ipeak,"gate_charge_time_candidate_s":tcharge,
   "miller_interval_candidate_s":tmiller,"switching_energy_candidate_j":esw,
   "switching_loss_candidate_w":esw*f,"gate_drive_loss_candidate_w":pdrive,
   "combined_loss_candidate_w":ptotal,
   "driver_resistor_loss_candidate_w":pdrive*cfg["driver_resistance_ohm"]/rtot,
   "external_resistor_loss_candidate_w":pdrive*rg/rtot,
   "internal_gate_loss_candidate_w":pdrive*cfg["internal_gate_resistance_ohm"]/rtot})
 return {"status":"first_order_gate_driver_candidate","sweep":rows,
  "interpretation":"Higher external gate resistance reduces peak gate current and generally lengthens switching intervals; these estimates assume peak current during gate-charge transfer and do not resolve nonlinear Miller plateau or parasitic inductance.",
  "warning":"Not a driver rating, validated switching loss, thermal analysis or optimized design. Gate charge must correspond to stated VDS, ID and gate drive conditions."}
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("config_json");ap.add_argument("--out",default="pmos002_gate_driver_report.json");a=ap.parse_args()
 cfg=json.loads(Path(a.config_json).read_text());r=analyze(cfg);Path(a.out).write_text(json.dumps(r,indent=2)+"\n");print(json.dumps(r,indent=2))
if __name__=="__main__":main()
