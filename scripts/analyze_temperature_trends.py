#!/usr/bin/env python3
"""Extract empirical temperature trends from power-MOSFET measurement CSV.

Requires repeated measurements at multiple temperatures. Candidate trends only;
does not automatically alter a compact-model card.
"""
import argparse
import csv
import json
import math
from pathlib import Path

def read_rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        reader=csv.DictReader(f)
        required={"measurement_type","voltage_v","current_a","temperature_c"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must include: "+", ".join(sorted(required)))
        rows=[]
        for line,row in enumerate(reader,2):
            kind=(row.get("measurement_type") or "").strip().lower()
            if kind not in {"rds_on","diode_forward"}: continue
            item={"kind":kind,"line":line}
            for key in ("voltage_v","current_a","temperature_c"):
                raw=(row.get(key) or "").strip()
                try: value=float(raw) if raw else None
                except ValueError as exc: raise ValueError(f"Invalid {key} on line {line}") from exc
                if value is not None and not math.isfinite(value):
                    raise ValueError(f"Non-finite {key} on line {line}")
                item[key]=value
            if any(item[k] is None for k in ("voltage_v","current_a","temperature_c")):
                raise ValueError(f"{kind} row on line {line} requires voltage_v, current_a and temperature_c")
            rows.append(item)
    return rows

def linear_fit(xs,ys):
    if len(xs)<2 or len(set(xs))<2: raise ValueError("At least two distinct temperatures are required")
    xm=sum(xs)/len(xs); ym=sum(ys)/len(ys)
    den=sum((x-xm)**2 for x in xs)
    slope=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/den
    intercept=ym-slope*xm
    residual=[y-(intercept+slope*x) for x,y in zip(xs,ys)]
    rmse=math.sqrt(sum(e*e for e in residual)/len(residual))
    return slope,intercept,rmse

def analyze(rows):
    rds={}; diode={}
    for row in rows:
        temp=row["temperature_c"]
        if row["kind"]=="rds_on":
            if row["current_a"]<=0 or row["voltage_v"]<=0:
                raise ValueError("rds_on requires positive VDS and ID")
            rds.setdefault(temp,[]).append(row["voltage_v"]/row["current_a"])
        else:
            if row["current_a"]<=0 or row["voltage_v"]<=0:
                raise ValueError("diode_forward requires positive forward voltage and current")
            diode.setdefault(temp,[]).append((row["voltage_v"],row["current_a"]))
    out={"status":"EMPIRICAL_TEMPERATURE_TREND_CANDIDATE","rds_on":None,
         "diode_forward":None,"limitations":[
         "Use identical current, gate drive, pulse width and measurement method across temperatures.",
         "RDS(on) trend is based on supplied VDS/ID ratios; self-heating and fixture resistance are not removed.",
         "Diode trend compares forward voltage at overlapping current points using linear interpolation.",
         "Linear temperature fits are local empirical approximations, not validated physical compact-model equations.",
         "No VTO/KP temperature extraction or automatic VDMOS card update is performed."]}
    if rds:
        temps=sorted(rds)
        med=[sorted(rds[t])[len(rds[t])//2] for t in temps]
        if len(temps)<2: raise ValueError("rds_on requires at least two temperatures")
        slope,intercept,rmse=linear_fit(temps,med)
        tref=temps[0]; rref=med[0]
        out["rds_on"]={"points":[{"temperature_c":t,"median_ohm":v,"sample_count":len(rds[t])} for t,v in zip(temps,med)],
                       "reference_temperature_c":tref,"reference_resistance_ohm":rref,
                       "linear_coefficient_per_c":slope/rref,
                       "slope_ohm_per_c":slope,"intercept_ohm":intercept,"rmse_ohm":rmse}
    if diode:
        temps=sorted(diode)
        if len(temps)<2: raise ValueError("diode_forward requires at least two temperatures")
        # Use common current interval and interpolate VF at the geometric mean current.
        low=max(min(i for _,i in diode[t]) for t in temps)
        high=min(max(i for _,i in diode[t]) for t in temps)
        if low>high: raise ValueError("Diode temperature datasets need an overlapping current range")
        target=math.sqrt(low*high) if low>0 else (low+high)/2
        vf=[]
        for t in temps:
            pts=sorted(diode[t],key=lambda p:p[1])
            found=None
            for (v1,i1),(v2,i2) in zip(pts,pts[1:]):
                if i1<=target<=i2:
                    frac=(target-i1)/(i2-i1)
                    found=v1+frac*(v2-v1); break
            if found is None:
                if len(pts)==1 and pts[0][1]==target: found=pts[0][0]
                else: raise ValueError("Need at least two diode current points spanning comparison current at each temperature")
            vf.append(found)
        slope,intercept,rmse=linear_fit(temps,vf)
        out["diode_forward"]={"comparison_current_a":target,
             "points":[{"temperature_c":t,"forward_voltage_v":v} for t,v in zip(temps,vf)],
             "slope_v_per_c":slope,"intercept_v":intercept,"rmse_v":rmse}
    if not rds and not diode: raise ValueError("No rds_on or diode_forward rows found")
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    ap.add_argument("--out",type=Path,default=Path("temperature_trend_report.json"))
    args=ap.parse_args()
    report=analyze(read_rows(args.csv))
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
