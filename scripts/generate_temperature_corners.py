#!/usr/bin/env python3
"""Render separately selectable, reviewed VDMOS temperature-corner libraries.

No temperature interpolation is performed. Every corner must contain a complete
explicit parameter set and provenance; square-law fit results are not auto-mapped.
"""
import argparse
import json
import re
from pathlib import Path
try:
    from .generate_vdmos_candidate import validate
except ImportError:
    from generate_vdmos_candidate import validate

def validate_corners(data):
    if data.get("schema_version")!="1.0":
        raise ValueError("schema_version must be '1.0'")
    corners=data.get("corners")
    if not isinstance(corners,list) or len(corners)<2:
        raise ValueError("At least two temperature corners are required")
    seen_names=set(); seen_temps=set()
    for corner in corners:
        name=corner.get("corner_name","")
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*",name):
            raise ValueError("corner_name must be a SPICE-safe identifier")
        if name in seen_names: raise ValueError("corner names must be unique")
        seen_names.add(name)
        temp=corner.get("temperature_c")
        if isinstance(temp,bool) or not isinstance(temp,(int,float)):
            raise ValueError("temperature_c must be numeric")
        if temp in seen_temps: raise ValueError("temperature corners must be unique")
        seen_temps.add(temp)
        candidate={"schema_version":"1.0","model_name":corner.get("model_name"),
                   "provenance":{**corner.get("provenance",{}),"temperature_c":temp},
                   "parameters":corner.get("parameters",{}),"approval":corner.get("approval")}
        validate(candidate)
    return sorted(corners,key=lambda c:c["temperature_c"])

def render(data):
    corners=validate_corners(data)
    lines=["* INCFAB temperature-corner VDMOS candidate library",
           "* Select exactly one section with: .lib \"file.lib\" <CORNER_NAME>",
           "* No interpolation; each corner is a separately reviewed parameter set.",
           "* Not calibrated/qualified unless provenance and independent validation support it."]
    for corner in corners:
        model=corner["model_name"]
        lines += [f".lib {corner['corner_name']}",
                  f"* Temperature: {corner['temperature_c']} C",
                  f"* Device: {corner['provenance']['device_id']}; data: {corner['provenance']['data_status']}",
                  f".model {model} VDMOS ("]
        for key,value in corner["parameters"].items():
            lines.append(f"+ {key}={value:.12g}")
        lines += [")",f".endl {corner['corner_name']}"]
    return "\n".join(lines)+"\n"

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config",type=Path)
    ap.add_argument("--out",type=Path,default=Path("generated/incfab_temperature_corners.lib"))
    args=ap.parse_args()
    data=json.loads(args.config.read_text(encoding="utf-8"))
    output=render(data)
    args.out.parent.mkdir(parents=True,exist_ok=True)
    args.out.write_text(output,encoding="utf-8")
    print(f"Rendered {len(data['corners'])} reviewed temperature corners to {args.out}")
    print("Candidate only: validate each selected corner against held-out measured data.")

if __name__=="__main__": main()
