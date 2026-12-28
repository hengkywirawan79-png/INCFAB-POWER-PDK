#!/usr/bin/env python3
"""Calculate junction-temperature rise from measured/simulated power and a Foster RC network.

Power is held constant at the left sample over each interval (zero-order hold).
This is a thermal post-processor; it does not feed temperature back into ngspice.
"""
import argparse
import csv
import json
import math
from pathlib import Path

def load_power_csv(path):
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        required={"time_s","power_w"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV requires time_s,power_w")
        rows=[]
        for line,row in enumerate(reader,2):
            try:
                t=float(row["time_s"]); p=float(row["power_w"])
            except (TypeError,ValueError) as exc:
                raise ValueError(f"Invalid numeric value on line {line}") from exc
            if not math.isfinite(t) or not math.isfinite(p) or p<0:
                raise ValueError(f"Non-finite time or negative/non-finite power on line {line}")
            rows.append((t,p))
    if len(rows)<2: raise ValueError("At least two power samples are required")
    if rows[0][0]<0 or any(b[0]<=a[0] for a,b in zip(rows,rows[1:])):
        raise ValueError("time_s must be non-negative and strictly increasing")
    return rows

def calculate(rows, branches, initial_rise_c=0.0, ambient_c=25.0):
    if len(rows)<2: raise ValueError("At least two power samples are required")
    if not math.isfinite(initial_rise_c) or initial_rise_c<0:
        raise ValueError("initial_rise_c must be finite and non-negative")
    if not math.isfinite(ambient_c): raise ValueError("ambient_c must be finite")
    if not branches: raise ValueError("At least one Foster branch is required")
    checked=[]
    for i,b in enumerate(branches):
        try: r=float(b["rth_c_per_w"]); tau=float(b["tau_s"])
        except (KeyError,TypeError,ValueError) as exc: raise ValueError(f"Invalid Foster branch {i}") from exc
        if not math.isfinite(r) or not math.isfinite(tau) or r<=0 or tau<=0:
            raise ValueError(f"Foster branch {i} requires positive finite Rth and tau")
        checked.append((r,tau))
    if rows[0][0]<0 or any(not math.isfinite(t) or not math.isfinite(p) or p<0 for t,p in rows):
        raise ValueError("Times and powers must be finite; times non-negative and power non-negative")
    if any(b[0]<=a[0] for a,b in zip(rows,rows[1:])):
        raise ValueError("time_s must be strictly increasing")
    states=[initial_rise_c* (r/sum(x[0] for x in checked)) for r,_ in checked]
    total_r=sum(r for r,_ in checked)
    output=[]
    for idx,(t,p) in enumerate(rows):
        if idx:
            dt=t-rows[idx-1][0]
            prev_power=rows[idx-1][1]
            states=[state*math.exp(-dt/tau)+prev_power*r*(1-math.exp(-dt/tau))
                    for state,(r,tau) in zip(states,checked)]
        rise=sum(states)
        output.append({"time_s":t,"power_w":p,"temperature_rise_c":rise,
                       "junction_temperature_c":ambient_c+rise})
    return {"status":"FOSTER_THERMAL_RESPONSE_ESTIMATE_NOT_ELECTROTHERMAL_DEVICE_VALIDATION",
            "ambient_temperature_c":ambient_c,
            "steady_state_thermal_resistance_c_per_w":total_r,
            "branch_count":len(checked),
            "branches":[{"rth_c_per_w":r,"tau_s":tau,"cth_j_per_c":tau/r}
                        for r,tau in checked],
            "integration":"Exact first-order state update with zero-order-held power per interval.",
            "samples":output,
            "limitations":[
                "Temperature is calculated from supplied power; no electrical-temperature feedback is solved.",
                "Foster parameters must come from the same device/package, mounting and cooling boundary conditions.",
                "Power is held at the preceding sample across each interval; refine sampling around fast pulses.",
                "A scalar junction temperature does not represent spatial hot spots or die-level gradients.",
                "Do not use this estimate to establish SOA, maximum junction temperature or safety ratings."]}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("power_csv",type=Path)
    ap.add_argument("thermal_json",type=Path,help="JSON with branches:[{rth_c_per_w,tau_s},...]")
    ap.add_argument("--ambient-c",type=float,default=25.0)
    ap.add_argument("--initial-rise-c",type=float,default=0.0)
    ap.add_argument("--out",type=Path,default=Path("electrothermal_response.json"))
    args=ap.parse_args()
    cfg=json.loads(args.thermal_json.read_text(encoding="utf-8"))
    result=calculate(load_power_csv(args.power_csv),cfg["branches"],args.initial_rise_c,args.ambient_c)
    args.out.write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))

if __name__=="__main__": main()
