#!/usr/bin/env python3
"""Validate an explicit VDMOS parameter set and render an ngspice model library.

This tool intentionally does not convert square-law fit coefficients into VDMOS
parameters. The user must provide reviewed VDMOS parameters and measurement provenance.
"""
import argparse, json, re
from pathlib import Path

ALLOWED = {
    "VTO": (float, -20.0, 20.0), "KP": (float, 1e-12, 1e6),
    "RD": (float, 0.0, 1e3), "RS": (float, 0.0, 1e3),
    "RG": (float, 0.0, 1e6), "CGS": (float, 0.0, 1.0),
    "CGDMAX": (float, 0.0, 1.0), "CGDMIN": (float, 0.0, 1.0),
    "A": (float, 1e-6, 1e6), "IS": (float, 1e-30, 1e3),
    "N": (float, 0.1, 10.0), "CJO": (float, 0.0, 1.0),
    "M": (float, 0.0, 1.0), "VJ": (float, 0.01, 10.0),
    "BV": (float, 0.1, 1e6), "IBV": (float, 1e-15, 1e3),
    "TT": (float, 0.0, 1.0), "TNOM": (float, -100.0, 300.0)
}
REQUIRED = {"VTO","KP","RD","RS","RG","CGS","CGDMAX","CGDMIN","A",
            "IS","N","CJO","M","VJ","BV","IBV","TT","TNOM"}

def validate(data):
    if data.get("schema_version") != "1.0":
        raise ValueError("schema_version must be '1.0'")
    name=data.get("model_name","")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",name):
        raise ValueError("model_name must be a SPICE-safe identifier")
    provenance=data.get("provenance",{})
    if not provenance.get("device_id") or not provenance.get("temperature_c"):
        raise ValueError("provenance.device_id and temperature_c are required")
    if provenance.get("data_status") not in ("measured","synthetic","illustrative"):
        raise ValueError("provenance.data_status must be measured, synthetic or illustrative")
    p=data.get("parameters",{})
    missing=REQUIRED-set(p)
    extra=set(p)-REQUIRED
    if missing or extra:
        raise ValueError(f"parameter mismatch; missing={sorted(missing)}, unsupported={sorted(extra)}")
    for key,(typ,lo,hi) in ALLOWED.items():
        value=p[key]
        if isinstance(value,bool) or not isinstance(value,(int,float)) or not lo <= value <= hi:
            raise ValueError(f"{key} must be numeric in range [{lo}, {hi}]")
    if p["CGDMIN"] > p["CGDMAX"]:
        raise ValueError("CGDMIN must not exceed CGDMAX")
    if p["BV"] <= p["VTO"]:
        raise ValueError("BV must exceed VTO")
    if data.get("approval") != "engineering_reviewed":
        raise ValueError("Set approval='engineering_reviewed' only after independent engineering review")
    return data

def render(data):
    validate(data)
    p=data["parameters"]
    name=data["model_name"]
    prov=data["provenance"]
    lines=[
        "* INCFAB generated VDMOS model candidate",
        "* NOT automatically calibrated or qualified for production.",
        f"* Device: {prov['device_id']}; temperature: {prov['temperature_c']} C",
        f"* Data status: {prov['data_status']}; source: {prov.get('source','unspecified')}",
        f"* Review: {data.get('review_note','No review note supplied')}",
        f".lib {name}_LIB",
        f".model {name} VDMOS ("
    ]
    for key in ("VTO","KP","RD","RS","RG","CGS","CGDMAX","CGDMIN","A",
                "IS","N","CJO","M","VJ","BV","IBV","TT","TNOM"):
        lines.append(f"+ {key}={p[key]:.12g}")
    lines += [")",f".endl {name}_LIB",""]
    return "\n".join(lines)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config",type=Path)
    ap.add_argument("--out",type=Path,default=Path("generated/incfab_candidate.lib"))
    args=ap.parse_args()
    data=json.loads(args.config.read_text(encoding="utf-8"))
    text=render(data)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(text,encoding="utf-8")
    print(f"Rendered candidate model: {args.out}")
    print("STATUS: engineering candidate only; run ngspice and compare against held-out measured data.")

if __name__=="__main__": main()
