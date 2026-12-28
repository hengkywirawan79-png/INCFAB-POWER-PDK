#!/usr/bin/env python3
"""Black-box DC calibration of a VDMOS card by repeated ngspice operating points.

Requires ngspice on PATH. Uses measured transfer/output CSV rows. The optimizer
fits only VTO, KP, RD and RS; all other VDMOS values are held fixed.
"""
import argparse, csv, json, math, re, shutil, subprocess, tempfile
from pathlib import Path

PARAMS=("VTO","KP","RD","RS")
VALUE_RE=re.compile(r"i\\(vds\\)\\s*=\\s*([-+]?(?:[0-9]*\\.)?[0-9]+(?:[eE][-+]?[0-9]+)?)",re.I)

def load_data(path):
    with path.open(newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        required={"measurement_type","vgs_v","vds_v","id_a"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must contain measurement_type,vgs_v,vds_v,id_a")
        rows=[]
        for n,r in enumerate(reader,2):
            try:
                item={"type":r["measurement_type"].strip().lower(),
                      "vgs":float(r["vgs_v"]),"vds":float(r["vds_v"]),
                      "id":float(r["id_a"])}
            except (AttributeError,ValueError):
                raise ValueError(f"Invalid numeric data on line {n}")
            if item["type"] not in ("transfer","output") or item["vds"]<0 or item["id"]<0:
                raise ValueError(f"Invalid DC point on line {n}")
            if not all(math.isfinite(item[k]) for k in ("vgs","vds","id")):
                raise ValueError(f"Non-finite DC point on line {n}")
            rows.append(item)
    if len(rows)<4 or not {"transfer","output"}.issubset({r["type"] for r in rows}):
        raise ValueError("Need at least four points including transfer and output data")
    return rows

def netlist(params, row, model_name):
    lines=["* INCFAB automated DC calibration point",
           f".model {model_name} VDMOS ("]
    for k,v in params.items():
        lines.append(f"+ {k}={v:.12g}")
    lines += [")",f"VDS D 0 {row['vds']:.12g}",f"VGS G 0 {row['vgs']:.12g}",
              f"M1 D G 0 0 {model_name}",".control","op","print -i(VDS)","quit",".endc",".end",""]
    return "\n".join(lines)

def simulate_point(params,row,ngspice="ngspice"):
    if not shutil.which(ngspice):
        raise RuntimeError(f"{ngspice} executable not found; install ngspice first")
    with tempfile.TemporaryDirectory(prefix="incfab-fit-") as td:
        deck=Path(td)/"point.cir"
        deck.write_text(netlist(params,row,"INCFAB_CAL"),encoding="utf-8")
        proc=subprocess.run([ngspice,"-b",str(deck)],capture_output=True,text=True,timeout=30)
        output=proc.stdout+"\n"+proc.stderr
        match=VALUE_RE.search(output)
        if proc.returncode!=0 or not match:
            raise RuntimeError("ngspice failed to return drain current: "+output[-1500:])
        return abs(float(match.group(1)))

def rmse(params, rows, runner):
    errors=[]
    for row in rows:
        predicted=runner(params,row)
        errors.append(predicted-row["id"])
    return math.sqrt(sum(e*e for e in errors)/len(errors))

def fit(rows, initial, bounds, runner, max_iterations=80):
    params={k:float(initial[k]) for k in PARAMS}
    for k in PARAMS:
        lo,hi=map(float,bounds[k])
        if not lo<=params[k]<=hi or lo>=hi:
            raise ValueError(f"Invalid initial value/bounds for {k}")
    score=rmse(params,rows,runner)
    steps={k:max((bounds[k][1]-bounds[k][0])*0.2,1e-9) for k in PARAMS}
    for _ in range(max_iterations):
        changed=False
        for key in PARAMS:
            for direction in (-1,1):
                trial=dict(params)
                trial[key]=min(max(params[key]+direction*steps[key],bounds[key][0]),bounds[key][1])
                if trial[key]==params[key]: continue
                value=rmse(trial,rows,runner)
                if value<score:
                    params,score,changed=trial,value,True
        if not changed:
            steps={k:v*0.5 for k,v in steps.items()}
            if max(steps.values())<1e-8: break
    return params,score

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv",type=Path)
    ap.add_argument("config",type=Path,help="Reviewed starting VDMOS JSON configuration")
    ap.add_argument("--out",type=Path,default=Path("dc_calibration_report.json"))
    ap.add_argument("--iterations",type=int,default=80)
    args=ap.parse_args()
    data=load_data(args.csv)
    cfg=json.loads(args.config.read_text(encoding="utf-8"))
    if cfg.get("approval")!="engineering_reviewed":
        raise ValueError("Starting config must be explicitly engineering_reviewed")
    if cfg.get("provenance",{}).get("data_status")!="measured":
        raise ValueError("Calibration requires a config provenance data_status='measured'")
    initial=cfg["parameters"]
    bounds=cfg.get("calibration_bounds",{})
    if any(k not in bounds for k in PARAMS):
        raise ValueError("Config must define calibration_bounds for VTO, KP, RD and RS")
    fitted,error=fit(data,initial,bounds,lambda p,r:simulate_point(p,r),args.iterations)
    report={"status":"EXPERIMENTAL_NGSPICE_DC_FIT_REQUIRES_INDEPENDENT_VALIDATION",
            "source_csv":str(args.csv),"device_id":cfg["provenance"]["device_id"],
            "point_count":len(data),"fitted_parameters":fitted,
            "held_fixed_parameters":{k:v for k,v in initial.items() if k not in PARAMS},
            "metrics":{"current_rmse_a":error},
            "limitations":["Fits VTO, KP, RD and RS only; all other model parameters are held fixed.",
             "Coordinate search is a simple bounded optimizer, not a global optimum guarantee.",
             "Use separate held-out measured curves and multiple temperatures for validation.",
             "No switching, capacitance, thermal, avalanche, SOA or reliability calibration.",
             "No automatic replacement of the baseline model library."]}
    args.out.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,indent=2))

if __name__=="__main__": main()
