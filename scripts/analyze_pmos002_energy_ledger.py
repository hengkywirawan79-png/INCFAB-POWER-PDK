#!/usr/bin/env python3
"""Waveform-based PMOS-002 energy ledger with explicit stored-energy terms.

Input rows must be synchronized samples from one simulation/measurement run.
This analyzer does not infer missing currents or repair sign conventions.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path

FIELDS=("time_s","bus_voltage_v","bus_current_a","gate_drive_v","gate_current_a",
        "vds_v","ids_a","diode_voltage_v","diode_current_a","load_voltage_v",
        "load_current_a","inductor_current_a","qoss_c","qgate_c")

def load_csv(path):
 with open(path,newline="") as f:
  reader=csv.DictReader(f)
  missing=set(FIELDS)-set(reader.fieldnames or [])
  if missing: raise ValueError("missing columns: "+", ".join(sorted(missing)))
  rows=[]
  for line,row in enumerate(reader,2):
   item={}
   for key in FIELDS:
    try: item[key]=float(row[key])
    except (TypeError,ValueError): raise ValueError(f"line {line}: invalid {key}")
    if not math.isfinite(item[key]): raise ValueError(f"line {line}: non-finite {key}")
   rows.append(item)
 return rows

def integrate_product(rows,a,b):
 return sum(0.5*(r0[a]*r0[b]+r1[a]*r1[b])*(r1["time_s"]-r0["time_s"])
            for r0,r1 in zip(rows,rows[1:]))

def analyze(rows,inductance_h):
 if len(rows)<2: raise ValueError("at least two samples are required")
 if not math.isfinite(inductance_h) or inductance_h<=0: raise ValueError("inductance must be positive")
 for a,b in zip(rows,rows[1:]):
  if b["time_s"]<=a["time_s"]: raise ValueError("time samples must be strictly increasing")
 # Positive conventions: bus/gate deliver energy into circuit; device/load terms dissipate.
 bus=integrate_product(rows,"bus_voltage_v","bus_current_a")
 gate=integrate_product(rows,"gate_drive_v","gate_current_a")
 channel=integrate_product(rows,"vds_v","ids_a")
 diode=integrate_product(rows,"diode_voltage_v","diode_current_a")
 load=integrate_product(rows,"load_voltage_v","load_current_a")
 l0=0.5*inductance_h*rows[0]["inductor_current_a"]**2
 l1=0.5*inductance_h*rows[-1]["inductor_current_a"]**2
 # Path-integral approximation: trapezoidal integral of V*dQ for output and gate charge.
 eoss=sum(0.5*(r0["vds_v"]+r1["vds_v"])*(r1["qoss_c"]-r0["qoss_c"])
          for r0,r1 in zip(rows,rows[1:]))
 egate_stored=sum(0.5*(r0["gate_drive_v"]+r1["gate_drive_v"])*(r1["qgate_c"]-r0["qgate_c"])
          for r0,r1 in zip(rows,rows[1:]))
 stored_l=l1-l0
 residual=bus+gate-channel-diode-load-stored_l-eoss-egate_stored
 scale=max(abs(bus)+abs(gate),abs(channel)+abs(diode)+abs(load)+abs(stored_l)+abs(eoss)+abs(egate_stored),1e-30)
 return {"status":"waveform_energy_ledger_candidate",
  "energy_j":{"bus_input":bus,"gate_driver_input":gate,"channel_dissipation":channel,
   "diode_dissipation":diode,"load_dissipation":load,"inductor_stored_change":stored_l,
   "output_charge_path_integral":eoss,"gate_charge_path_integral":egate_stored},
  "residual_j":residual,"normalized_residual":residual/scale,
  "sample_count":len(rows),
  "warnings":["qoss_c and qgate_c are path-integrated charge coordinates; charge-path integrals are not guaranteed to equal absolute stored energy for nonlinear multi-terminal devices",
   "the ledger is only as complete as supplied synchronized signals and sign conventions",
   "thermal boundary, parasitic/package elements and recovery stored energy are not independently represented",
   "a small residual does not prove model or measurement validity"]}

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("csv")
 ap.add_argument("--inductance-h",type=float,required=True); ap.add_argument("--out",default="pmos002_energy_ledger.json")
 a=ap.parse_args(); result=analyze(load_csv(a.csv),a.inductance_h)
 Path(a.out).write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2))
if __name__=="__main__":main()
