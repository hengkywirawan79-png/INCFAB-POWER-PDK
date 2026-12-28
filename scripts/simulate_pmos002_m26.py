#!/usr/bin/env python3
"""PMOS-002 reduced-order transient with diode recovery state and implicit L update."""
from __future__ import annotations
import argparse, csv, json, math
from pathlib import Path
from solve_pmos002_charge_step import solve_charge_step

DEFAULTS = {
 "time_step_s":2e-9,"stop_time_s":8e-6,"bus_voltage_v":24.0,
 "inductance_h":100e-6,"load_resistance_ohm":0.2,"gate_resistance_ohm":5.0,
 "gate_drive_on_v":8.0,"gate_drive_off_v":0.0,"gate_on_time_s":0.5e-6,
 "gate_off_time_s":5e-6,"diode_forward_v":0.8,"diode_resistance_ohm":0.05,
 "recovery_charge_per_amp_s":100e-9,"recovery_tau_s":100e-9,
 "ambient_c":25.0,"thermal_rth_c_per_w":1.0,"thermal_tau_s":1e-3,
 "initial_vgs_v":0.0,"initial_vds_v":24.0,"initial_inductor_current_a":0.0
}

def validate_config(user):
 c=DEFAULTS.copy(); c.update(user or {})
 unknown=set(user or {})-set(c)
 if unknown: raise ValueError("unknown config keys: "+", ".join(sorted(unknown)))
 for k in ("time_step_s","stop_time_s","inductance_h","gate_resistance_ohm",
           "diode_resistance_ohm","recovery_tau_s","thermal_tau_s"):
  if not math.isfinite(c[k]) or c[k]<=0: raise ValueError(k+" must be finite and positive")
 for k in ("load_resistance_ohm","recovery_charge_per_amp_s","thermal_rth_c_per_w"):
  if not math.isfinite(c[k]) or c[k]<0: raise ValueError(k+" must be finite and non-negative")
 if c["stop_time_s"]<=0 or c["bus_voltage_v"]<0: raise ValueError("invalid stop time or bus voltage")
 if c["gate_off_time_s"]<=c["gate_on_time_s"]: raise ValueError("gate off must follow gate on")
 return c

def recovery_state_step(stored_charge_c, forward_diode_current_a, dt_s, charge_per_amp_s, tau_s):
 """Accumulate forward stored charge or exponentially extract it under reverse bias."""
 if stored_charge_c<0 or forward_diode_current_a<0 or dt_s<=0 or charge_per_amp_s<0 or tau_s<=0:
  raise ValueError("recovery state inputs must be non-negative and time constants positive")
 if forward_diode_current_a>0:
  qnext=stored_charge_c+forward_diode_current_a*dt_s
  return qnext,0.0
 current=stored_charge_c/tau_s
 qnext=stored_charge_c*math.exp(-dt_s/tau_s)
 return qnext,current

def implicit_inductor_step(current_a,bus_v,device_v,load_r,inductance_h,dt_s):
 """Backward-Euler solution for L di/dt = Vbus - Vdevice - R*i."""
 if inductance_h<=0 or dt_s<=0 or load_r<0: raise ValueError("invalid inductor-step parameters")
 value=(current_a+dt_s*(bus_v-device_v)/inductance_h)/(1+dt_s*load_r/inductance_h)
 return max(0.0,value)

def energy_diagnostics(bus_j,channel_j,diode_j,load_j,inductor_delta_j,capacitor_delta_j=0.0):
 """Partial residual: input minus modeled dissipations and stored-energy changes."""
 residual=bus_j-channel_j-diode_j-load_j-inductor_delta_j-capacitor_delta_j
 scale=max(abs(bus_j),abs(channel_j)+abs(diode_j)+abs(load_j)+abs(inductor_delta_j)+abs(capacitor_delta_j),1e-30)
 return {"partial_residual_j":residual,"normalized_partial_residual":residual/scale,
         "scope":"partial; gate-driver, diode-storage, parasitic and thermal-boundary terms omitted"}

def simulate(config=None,device_parameters=None):
 c=validate_config(config); dt=c["time_step_s"]; n=int(math.ceil(c["stop_time_s"]/dt))
 vgs,vds=c["initial_vgs_v"],c["initial_vds_v"]; il=c["initial_inductor_current_a"]
 theta=0.0; qrr=0.0; rows=[]; prev=None
 energies={k:0.0 for k in ("bus","channel","diode","load")}
 for k in range(n+1):
  t=min(k*dt,c["stop_time_s"])
  drive=c["gate_drive_on_v"] if c["gate_on_time_s"]<=t<c["gate_off_time_s"] else c["gate_drive_off_v"]
  temp=c["ambient_c"]+theta
  # Recovery current from charge stored during the preceding diode-conduction interval.
  irr=qrr/c["recovery_tau_s"]
  step=solve_charge_step(vgs,vds,dt,drive,c["gate_resistance_ohm"],il+irr,temp,
      diode_clamp_v=c["bus_voltage_v"]+c["diode_forward_v"],
      diode_resistance_ohm=c["diode_resistance_ohm"],device_parameters=device_parameters,
      tolerance_c=1e-13)
  if not step["converged"]:
   raise RuntimeError("charge solver failed at t=%g s"%t)
  ids,idio=step["channel_current_a"],step["diode_current_a"]
  pch=max(0.0,ids*max(step["vds_v"],0.0)); pd=idio*c["diode_forward_v"]
  pload=il*il*c["load_resistance_ohm"]; pbus=c["bus_voltage_v"]*il
  row={"time_s":t,"gate_drive_v":drive,"vgs_v":step["vgs_v"],"vds_v":step["vds_v"],
       "inductor_current_a":il,"channel_current_a":ids,"diode_current_a":idio,
       "reverse_recovery_current_a":irr,"stored_recovery_charge_c":qrr,
       "channel_power_w":pch,"diode_loss_w":pd,"load_loss_w":pload,"bus_power_w":pbus,
       "temperature_c":temp,"gate_residual_c":step["gate_residual_c"],
       "drain_residual_c":step["drain_residual_c"]}
  if prev is not None:
   energies["bus"]+=0.5*(prev["bus_power_w"]+pbus)*dt
   energies["channel"]+=0.5*(prev["channel_power_w"]+pch)*dt
   energies["diode"]+=0.5*(prev["diode_loss_w"]+pd)*dt
   energies["load"]+=0.5*(prev["load_loss_w"]+pload)*dt
   decay=math.exp(-dt/c["thermal_tau_s"])
   theta=theta*decay+prev["channel_power_w"]*c["thermal_rth_c_per_w"]*(1-decay)
   row["temperature_c"]=c["ambient_c"]+theta
  rows.append(row); prev=row
  if k<n:
   qrr,_=recovery_state_step(qrr,idio,dt,c["recovery_charge_per_amp_s"],c["recovery_tau_s"])
   il=implicit_inductor_step(il,c["bus_voltage_v"],step["vds_v"],c["load_resistance_ohm"],c["inductance_h"],dt)
   vgs,vds=step["vgs_v"],step["vds_v"]
 # Magnetic energy change is calculated from endpoints; capacitor storage is omitted.
 delta_l=0.5*c["inductance_h"]*(rows[-1]["inductor_current_a"]**2-rows[0]["inductor_current_a"]**2)
 diag=energy_diagnostics(energies["bus"],energies["channel"],energies["diode"],energies["load"],delta_l)
 return {"status":"milestone_26_reduced_order_candidate","points":rows,
  "bus_input_energy_j":energies["bus"],"channel_energy_j":energies["channel"],
  "diode_loss_energy_j":energies["diode"],"load_resistor_energy_j":energies["load"],
  "inductor_energy_change_j":delta_l,"energy_diagnostics":diag,
  "peak_vds_v":max(x["vds_v"] for x in rows),
  "peak_inductor_current_a":max(x["inductor_current_a"] for x in rows),
  "peak_temperature_c":max(x["temperature_c"] for x in rows),
  "max_abs_charge_residual_c":max(max(abs(x["gate_residual_c"]),abs(x["drain_residual_c"])) for x in rows),
  "limitations":["reverse recovery is a one-state charge reservoir approximation",
   "inductor uses backward Euler; gate/drain charge solve remains reduced-order",
   "capacitor stored energy and several parasitic/thermal terms are omitted",
   "energy residual is partial and is not proof of conservation or device validity"]}

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("config",nargs="?")
 ap.add_argument("--csv",default="pmos002_m26.csv"); ap.add_argument("--json",default="pmos002_m26.json")
 a=ap.parse_args(); cfg=json.loads(Path(a.config).read_text()) if a.config else {}; r=simulate(cfg)
 with open(a.csv,"w",newline="") as f:
  w=csv.DictWriter(f,fieldnames=r["points"][0].keys()); w.writeheader(); w.writerows(r["points"])
 Path(a.json).write_text(json.dumps({k:v for k,v in r.items() if k!="points"},indent=2)+"\n")
 print(json.dumps({k:v for k,v in r.items() if k!="points"},indent=2))
if __name__=="__main__": main()
