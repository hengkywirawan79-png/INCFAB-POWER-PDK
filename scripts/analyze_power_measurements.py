#!/usr/bin/env python3
"""Summarize measured power-MOSFET curves into a traceable JSON report.

CSV columns: measurement_type, voltage_v, current_a, capacitance_f,
time_s, gate_voltage_v, gate_charge_c, temperature_c.
Supported types: rds_on, ciss, coss, crss, gate_charge, diode_forward,
diode_reverse_recovery. Blank fields are allowed when not used by a row.
"""
import argparse, csv, json, math
from pathlib import Path

TYPES = {"rds_on", "ciss", "coss", "crss", "gate_charge",
         "diode_forward", "diode_reverse_recovery"}
NUMERIC = ("voltage_v", "current_a", "capacitance_f", "time_s",
           "gate_voltage_v", "gate_charge_c", "temperature_c")

def read_measurements(path):
    required = {"measurement_type", *NUMERIC}
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV headers required: " + ", ".join(sorted(required)))
        groups = {k: [] for k in TYPES}
        for line, row in enumerate(reader, 2):
            kind = (row.get("measurement_type") or "").strip().lower()
            if kind not in TYPES:
                raise ValueError(f"Unknown measurement_type on line {line}: {kind}")
            item = {}
            for key in NUMERIC:
                raw = (row.get(key) or "").strip()
                try:
                    item[key] = float(raw) if raw else None
                except ValueError:
                    raise ValueError(f"Invalid {key} on line {line}")
                if item[key] is not None and not math.isfinite(item[key]):
                    raise ValueError(f"Non-finite {key} on line {line}")
            groups[kind].append(item)
    return {k: v for k, v in groups.items() if v}

def median(values):
    values = sorted(values)
    n = len(values)
    if not n:
        return None
    return values[n//2] if n % 2 else (values[n//2-1]+values[n//2])/2

def require(item, keys, kind):
    if any(item.get(k) is None for k in keys):
        raise ValueError(f"{kind} rows require fields: {', '.join(keys)}")

def analyze(groups):
    out = {"status": "MEASUREMENT_SUMMARY_NOT_DEVICE_QUALIFICATION",
           "measurements": {}, "extraction": {}, "limitations": [
             "Use only one device, test setup and temperature per input file.",
             "RDS(on) is calculated pointwise as VDS/ID; ensure measurements are in the ohmic region.",
             "Capacitance values are reported as measured; no curve fitting or charge-equivalence validation is performed.",
             "Gate-charge landmarks are estimated by linear interpolation of supplied Qg versus VGS points.",
             "Reverse-recovery charge is the absolute-current time integral; define the integration window and baseline in the source data.",
             "No automatic VDMOS parameter-card update is performed. Independent validation is required."]}
    for kind, rows in groups.items():
        if kind in ("ciss", "coss", "crss"):
            for r in rows: require(r, ("voltage_v", "capacitance_f"), kind)
            out["measurements"][kind] = [{"vds_v":r["voltage_v"],"capacitance_f":r["capacitance_f"]} for r in sorted(rows,key=lambda x:x["voltage_v"])]
        elif kind == "rds_on":
            vals=[]
            for r in rows:
                require(r, ("voltage_v","current_a"),kind)
                if r["current_a"] <= 0: raise ValueError("rds_on current_a must be positive")
                vals.append(r["voltage_v"]/r["current_a"])
            out["extraction"]["RDS_ON_MEDIAN_OHM"] = median(vals)
            out["measurements"][kind] = {"sample_count":len(vals),"individual_ohm":vals}
        elif kind == "gate_charge":
            for r in rows: require(r,("gate_voltage_v","gate_charge_c"),kind)
            points=sorted(rows,key=lambda x:x["gate_charge_c"])
            q=[p["gate_charge_c"] for p in points]
            if any(b<a for a,b in zip(q,q[1:])): raise ValueError("gate charge must be monotonic")
            def voltage_at(target):
                for a,b in zip(points,points[1:]):
                    if a["gate_charge_c"] <= target <= b["gate_charge_c"]:
                        span=b["gate_charge_c"]-a["gate_charge_c"]
                        frac=0 if span==0 else (target-a["gate_charge_c"])/span
                        return a["gate_voltage_v"]+frac*(b["gate_voltage_v"]-a["gate_voltage_v"])
                return None
            qmax=q[-1]
            out["extraction"]["QG_TOTAL_C"] = qmax
            out["extraction"]["QGS_TO_MILLER_START_C"] = None
            out["extraction"]["QGD_MILLER_C"] = None
            out["measurements"][kind]={"points":[{"q_c":p["gate_charge_c"],"vgs_v":p["gate_voltage_v"]} for p in points],
                                       "note":"Miller plateau boundaries require explicit plateau annotation; not inferred from this simple curve."}
        elif kind == "diode_forward":
            for r in rows: require(r,("current_a","voltage_v"),kind)
            out["measurements"][kind]=[{"current_a":r["current_a"],"vf_v":r["voltage_v"]} for r in rows]
        elif kind == "diode_reverse_recovery":
            for r in rows: require(r,("time_s","current_a"),kind)
            pts=sorted(rows,key=lambda x:x["time_s"])
            if len(pts)<2 or any(b["time_s"]<=a["time_s"] for a,b in zip(pts,pts[1:])):
                raise ValueError("reverse-recovery time points must be strictly increasing")
            qrr=sum((b["time_s"]-a["time_s"])*(abs(a["current_a"])+abs(b["current_a"]))/2 for a,b in zip(pts,pts[1:]))
            out["extraction"]["QRR_ABS_INTEGRAL_C"]=qrr
            out["measurements"][kind]={"sample_count":len(pts),"time_window_s":[pts[0]["time_s"],pts[-1]["time_s"]]}
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    ap.add_argument("--out",type=Path,default=Path("power_measurement_report.json"))
    args=ap.parse_args()
    report=analyze(read_measurements(args.csv))
    args.out.write_text(json.dumps(report,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
