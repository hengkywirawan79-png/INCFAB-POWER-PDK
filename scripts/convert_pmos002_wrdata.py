#!/usr/bin/env python3
"""Convert ngspice wrdata output into the PMOS-002 correlation CSV schema.

Expected vector order from the reference deck:
time, v(dmon), i(vdsense), v(g), i(vdrv)
The drain-current sense source is oriented D -> DMON, so ngspice's
voltage-source current sign is reversed relative to positive device ID.
"""
from __future__ import annotations
import argparse, csv, math
from pathlib import Path

OUTPUT_FIELDS = ["data_source", "time_s", "vds_v", "id_a", "vgs_v"]

def convert(input_path, output_path, source="ngspice"):
    if source not in ("ngspice", "incfab"):
        raise ValueError("source must be ngspice or incfab")
    rows=[]
    with open(input_path, encoding="utf-8") as f:
        lines=[line.strip() for line in f if line.strip() and not line.lstrip().startswith("*")]
    if len(lines)<4:
        raise ValueError("wrdata input must contain a header and at least three samples")
    header=lines[0].lower().split()
    aliases={
        "time_s":("time","time_s"),
        "vds_v":("v(dmon)","vds","vds_v"),
        "sense_i":("i(vdsense)","idsense","sense_i"),
        "vgs_v":("v(g)","vgs","vgs_v"),
    }
    indices={}
    for key,names in aliases.items():
        matches=[i for i,name in enumerate(header) if name in names]
        if len(matches)!=1: raise ValueError(f"cannot uniquely identify {key} column in header: {header}")
        indices[key]=matches[0]
    for line_no,line in enumerate(lines[1:],2):
        parts=line.split()
        if len(parts)!=len(header): raise ValueError(f"column count mismatch on line {line_no}")
        try: vals=[float(x) for x in parts]
        except ValueError: raise ValueError(f"non-numeric sample on line {line_no}")
        if not all(math.isfinite(x) for x in vals): raise ValueError(f"non-finite sample on line {line_no}")
        rows.append({
          "data_source":source,
          "time_s":vals[indices["time_s"]],
          "vds_v":vals[indices["vds_v"]],
          "id_a":-vals[indices["sense_i"]] if source=="ngspice" else vals[indices["sense_i"]],
          "vgs_v":vals[indices["vgs_v"]],
        })
    if len(rows)<3: raise ValueError("at least three waveform samples are required")
    if any(b["time_s"]<=a["time_s"] for a,b in zip(rows,rows[1:])):
        raise ValueError("time samples must be strictly increasing")
    with open(output_path,"w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=OUTPUT_FIELDS);w.writeheader();w.writerows(rows)
    return len(rows)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input");ap.add_argument("output")
    ap.add_argument("--source",choices=("ngspice","incfab"),default="ngspice")
    a=ap.parse_args()
    n=convert(a.input,a.output,a.source)
    print(f"Wrote {n} samples to {a.output} (source={a.source})")
if __name__=="__main__": main()
