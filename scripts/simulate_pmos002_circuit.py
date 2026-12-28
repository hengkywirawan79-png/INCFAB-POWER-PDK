#!/usr/bin/env python3
"""Self-consistent low-side inductive-switching research solver for PMOS-002."""
import argparse, csv, json, math
from pathlib import Path
from model_pmos002 import parameters, drain_current, terminal_charges
DEFAULTS={"time_step_s":1e-9,"stop_time_s":10e-6,"bus_voltage_v":24.0,
"inductance_h":100e-6,"load_resistance_ohm":0.2,"drain_source_capacitance_f":1e-9,
"gate_resistance_ohm":5.0,"gate_source_capacitance_f":1e-9,"gate_drain_capacitance_f":2e-10,
"gate_drive_on_v":8.0,"gate_drive_off_v":0.0,"gate_on_time_s":0.5e-6,"gate_off_time_s":5e-6,
"diode_forward_v":0.8,"diode_series_ohm":0.05,"diode_recovery_charge_c":0.0,
"diode_recovery_tau_s":100e-9,"ambient_c":25.0,"thermal_rth_c_per_w":1.0,"thermal_tau_s":1e-3}
def _cfg(user):
 c=DEFAULTS.copy(); c.update(user or {})
 unknown=set(user or {})-set(c)
 if unknown: raise ValueError("unknown config keys: "+", ".join(sorted(unknown)))
 for k in ("time_step_s","stop_time_s","inductance_h","drain_source_capacitance_f","gate_resistance_ohm","gate_source_capacitance_f","diode_recovery_tau_s","thermal_tau_s"):
  if c[k]<=0: raise ValueError(k+" must be positive")
 for k in ("load_resistance_ohm","gate_drain_capacitance_f","diode_series_ohm","diode_recovery_charge_c","thermal_rth_c_per_w"):
  if c[k]<0: raise ValueError(k+" must be non-negative")
 if c["gate_off_time_s"]<=c["gate_on_time_s"]: raise ValueError("gate off time must follow gate on time")
 if c["bus_voltage_v"]<0: raise ValueError("bus voltage must be non-negative")
 return c
def simulate(config=None,device_parameters=None):
 c=_cfg(config); p=parameters(device_parameters); dt=c["time_step_s"]; n=int(math.ceil(c["stop_time_s"]/dt))
 vgs=0.0; vds=c["bus_voltage_v"]; il=0.0; theta=0.0; qrr=c["diode_recovery_charge_c"]
 rows=[]; energy=0.0; previous_power=0.0; previous_row=None
 for k in range(n+1):
  t=min(k*dt,c["stop_time_s"]); gate_on=c["gate_on_time_s"]<=t<c["gate_off_time_s"]
  vdrive=c["gate_drive_on_v"] if gate_on else c["gate_drive_off_v"]; temp=c["ambient_c"]+theta
  cgd=p["cgd_floor_f"]+p["cgd0_f"]/(1+abs(vds-vgs)/p["cgd_vj_v"])**p["cgd_exponent"]
  cgate=c["gate_source_capacitance_f"]+c["gate_drain_capacitance_f"]+cgd
  ig=(vdrive-vgs)/c["gate_resistance_ohm"]; ids=drain_current(vgs,max(vds,0.0),temp,p)
  diode_on=vds>c["bus_voltage_v"]+c["diode_forward_v"]
  idio=max(0.0,(vds-c["bus_voltage_v"]-c["diode_forward_v"])/max(c["diode_series_ohm"],1e-12)) if diode_on else 0.0
  if diode_on: qrr=max(qrr,il*c["diode_recovery_tau_s"])
  irr=(qrr/c["diode_recovery_tau_s"]) if gate_on and not diode_on else 0.0
  if not diode_on: qrr*=math.exp(-dt/c["diode_recovery_tau_s"])
  id_total=ids+irr
  dvgs=ig/max(cgate,1e-15)
  # Solve drain-node KCL using integrated nonlinear terminal drain charge.
  qd_old=terminal_charges(vgs,vds,params=p)["qd_c"]
  v_clamp=c["bus_voltage_v"]+c["diode_forward_v"]
  def drain_residual(v):
   qd=terminal_charges(vgs,v,params=p)["qd_c"]
   diode=max(0.0,(v-v_clamp)/max(c["diode_series_ohm"],1e-12))
   return qd-qd_old-dt*(il-id_total-diode)
  lo=0.0; hi=max(c["bus_voltage_v"]+100.0,vds+1.0)
  for _ in range(80):
   mid=0.5*(lo+hi)
   if drain_residual(mid)>0: hi=mid
   else: lo=mid
  vds_next=0.5*(lo+hi)
  idio_next=max(0.0,(vds_next-v_clamp)/max(c["diode_series_ohm"],1e-12))
  dil=(c["bus_voltage_v"]-vds-c["load_resistance_ohm"]*il)/c["inductance_h"]
  power=max(0.0,ids*max(vds,0.0))
  if k>0:
   decay=math.exp(-dt/c["thermal_tau_s"])
   theta=theta*decay+previous_power*c["thermal_rth_c_per_w"]*(1-decay); temp=c["ambient_c"]+theta
  row={"time_s":t,"gate_drive_v":vdrive,"vgs_v":vgs,"vds_v":vds,"inductor_current_a":il,
       "channel_current_a":ids,"diode_current_a":idio,"reverse_recovery_current_a":irr,
       "gate_current_a":ig,"power_w":power,"temperature_c":temp,"stored_recovery_charge_c":qrr}
  if previous_row: energy+=0.5*(previous_row["power_w"]+power)*dt
  rows.append(row); previous_row=row; previous_power=power
  if k<n:
   vgs=max(-5.0,min(20.0,vgs+dvgs*dt))
   vds=vds_next
   il=max(0.0,il+dil*dt)
 return {"status":"reduced_order_self_consistent_circuit_candidate",
 "assumptions":["lumped Cds and gate capacitance","piecewise resistive freewheel diode","simplified stored-charge reverse recovery","one-pole thermal response","explicit Euler integration; validate timestep convergence"],
 "points":rows,"channel_energy_j":energy,"load_energy_j":energy,"peak_drain_voltage_v":max(x["vds_v"] for x in rows),
 "peak_inductor_current_a":max(x["inductor_current_a"] for x in rows),
 "peak_device_power_w":max(x["power_w"] for x in rows),"peak_temperature_c":max(x["temperature_c"] for x in rows)}
def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("config",nargs="?")
 ap.add_argument("--csv",default="pmos002_circuit.csv"); ap.add_argument("--json",default="pmos002_circuit_summary.json")
 a=ap.parse_args(); cfg=json.loads(Path(a.config).read_text()) if a.config else {}; result=simulate(cfg)
 with open(a.csv,"w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=result["points"][0].keys()); w.writeheader(); w.writerows(result["points"])
 Path(a.json).write_text(json.dumps({k:v for k,v in result.items() if k!="points"},indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k!="points"},indent=2))
if __name__=="__main__": main()
