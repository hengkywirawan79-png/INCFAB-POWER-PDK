#!/usr/bin/env python3
"""PMOS-002 gate-driver transient with prescribed drain-voltage commutation.

This is a quasi-static charge-control experiment, not a self-consistent circuit
solver. VDS(t) is prescribed by the user; gate charge responds through Rg.
"""
import argparse, csv, json, math
from pathlib import Path
from model_pmos002 import parameters, terminal_charges, drain_current

def simulate(config):
    required=("time_step_s","stop_time_s","gate_drive_v","gate_resistance_ohm",
              "vds_initial_v","vds_final_v","vds_ramp_start_s","vds_ramp_end_s",
              "load_current_a","ambient_c","thermal_rth_c_per_w","thermal_tau_s")
    missing=[k for k in required if k not in config]
    if missing: raise ValueError("missing config keys: "+", ".join(missing))
    dt=config["time_step_s"]; stop=config["stop_time_s"]; rg=config["gate_resistance_ohm"]
    if dt<=0 or stop<=0 or rg<=0: raise ValueError("time step, stop time and gate resistance must be positive")
    if config["vds_ramp_end_s"]<=config["vds_ramp_start_s"]: raise ValueError("VDS ramp end must follow ramp start")
    if config["thermal_rth_c_per_w"]<0 or config["thermal_tau_s"]<=0: raise ValueError("thermal R must be non-negative and tau positive")
    p=parameters(config.get("device_parameters"))
    points=[]; vgs=0.0; theta=0.0; previous_power=0.0; qgate=terminal_charges(vgs,config["vds_initial_v"],params=p)["qg_c"]
    n=int(math.ceil(stop/dt))
    for i in range(n+1):
        t=min(i*dt,stop)
        a=(t-config["vds_ramp_start_s"])/(config["vds_ramp_end_s"]-config["vds_ramp_start_s"])
        a=max(0.0,min(1.0,a))
        vds=config["vds_initial_v"]+(config["vds_final_v"]-config["vds_initial_v"])*a
        temp=config["ambient_c"]+theta
        # Implicit gate-charge step: Qg(Vgs_new,Vds_new) = Qg_old + Ig*dt,
        # with Ig approximated by (Vdrive - Vgs_new)/Rg.
        target=qgate
        lo=-20.0; hi=max(20.0,config["gate_drive_v"]+20.0)
        for _ in range(80):
            mid=(lo+hi)/2
            q=terminal_charges(mid,vds,params=p)["qg_c"]
            residual=q-target-(config["gate_drive_v"]-mid)*dt/rg
            if residual>0: hi=mid
            else: lo=mid
        vgs=(lo+hi)/2
        qgate=terminal_charges(vgs,vds,params=p)["qg_c"]
        ig=(config["gate_drive_v"]-vgs)/rg
        ids=drain_current(vgs,max(0.0,vds),temp,p)
        power=max(0.0,ids*vds)
        if i>0:
            decay=math.exp(-dt/config["thermal_tau_s"])
            theta=theta*decay+previous_power*config["thermal_rth_c_per_w"]*(1-decay)
            temp=config["ambient_c"]+theta
        points.append({"time_s":t,"vgs_v":vgs,"vds_v":vds,"ig_a":ig,"id_a":ids,
                       "power_w":power,"temperature_c":temp,"gate_charge_c":qgate})
        previous_power=power
        if t>=stop: break
    energy=0.0
    for a,b in zip(points,points[1:]):
        energy+=(a["power_w"]+b["power_w"])*0.5*(b["time_s"]-a["time_s"])
    return {"status":"research_quasi_static_transient","assumption":"VDS trajectory is prescribed; not solved from a power circuit",
            "points":points,"window_energy_j":energy,"peak_power_w":max(x["power_w"] for x in points),
            "peak_temperature_c":max(x["temperature_c"] for x in points)}

def reverse_recovery_pulse(qrr_c,tau_s,time_s):
    """Simple exponential recovery-current magnitude after forced commutation."""
    if qrr_c<0 or tau_s<=0 or time_s<0: raise ValueError("Qrr/time must be non-negative and tau positive")
    return 0.0 if time_s<0 else (qrr_c/tau_s)*math.exp(-time_s/tau_s)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config"); ap.add_argument("--csv",default="pmos002_transient.csv"); ap.add_argument("--json",default="pmos002_transient.json")
    a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text())
    result=simulate(cfg)
    with open(a.csv,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=result["points"][0].keys()); w.writeheader(); w.writerows(result["points"])
    Path(a.json).write_text(json.dumps({k:v for k,v in result.items() if k!="points"},indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="points"},indent=2))
if __name__=="__main__": main()
