#!/usr/bin/env python3
"""Implicit two-node gate/drain charge step for the PMOS-002 research model.

Solves gate and drain charge balance simultaneously with damped Newton iteration.
This is a numerical experiment, not a validated power-device compact model.
"""
from __future__ import annotations
import argparse, json
from model_pmos002 import parameters, terminal_charges, drain_current

def solve_charge_step(vgs_old, vds_old, dt_s, gate_drive_v, gate_resistance_ohm,
                      inductor_current_a, temp_c=25.0, diode_clamp_v=None,
                      diode_resistance_ohm=0.05, device_parameters=None,
                      tolerance_c=1e-14, max_iterations=80):
    p=parameters(device_parameters)
    if dt_s<=0 or gate_resistance_ohm<=0 or diode_resistance_ohm<=0:
        raise ValueError("dt, gate resistance and diode resistance must be positive")
    if inductor_current_a<0 or tolerance_c<=0 or max_iterations<1:
        raise ValueError("invalid current, tolerance or iteration count")
    old=terminal_charges(vgs_old,vds_old,params=p)
    qg0,qd0=old["qg_c"],old["qd_c"]
    vgs,vds=vgs_old,vds_old
    def residual(x,y):
        q=terminal_charges(x,y,params=p)
        ig=(gate_drive_v-x)/gate_resistance_ohm
        diode=0.0 if diode_clamp_v is None else max(0.0,(y-diode_clamp_v)/diode_resistance_ohm)
        channel=drain_current(x,max(y,0.0),temp_c,p)
        return (q["qg_c"]-qg0-dt_s*ig,
                q["qd_c"]-qd0-dt_s*(inductor_current_a-channel-diode))
    for iteration in range(1,max_iterations+1):
        rg,rd=residual(vgs,vds)
        norm=max(abs(rg),abs(rd))
        if norm<=tolerance_c:
            q=terminal_charges(vgs,vds,params=p)
            diode=0.0 if diode_clamp_v is None else max(0.0,(vds-diode_clamp_v)/diode_resistance_ohm)
            channel=drain_current(vgs,max(vds,0.0),temp_c,p)
            return {"vgs_v":vgs,"vds_v":vds,"gate_residual_c":rg,"drain_residual_c":rd,
                    "gate_current_a":(gate_drive_v-vgs)/gate_resistance_ohm,
                    "channel_current_a":channel,"diode_current_a":diode,
                    "iterations":iteration,"converged":True,
                    "terminal_charges_c":q}
        hx=max(1e-6,abs(vgs)*1e-6); hy=max(1e-6,abs(vds)*1e-6)
        ag,bg=residual(vgs+hx,vds); cg,dg=residual(vgs,vds+hy)
        j11=(ag-rg)/hx; j21=(bg-rd)/hx
        j12=(cg-rg)/hy; j22=(dg-rd)/hy
        det=j11*j22-j12*j21
        if abs(det)<1e-30: break
        dx=(-rg*j22+j12*rd)/det
        dy=(-j11*rd+j21*rg)/det
        accepted=False; scale=1.0
        for _ in range(24):
            nx=max(-5.0,min(25.0,vgs+scale*dx))
            ny=max(0.0,min(1e4,vds+scale*dy))
            nr=residual(nx,ny)
            if max(abs(nr[0]),abs(nr[1])) < norm:
                vgs,vds=nx,ny; accepted=True; break
            scale*=0.5
        if not accepted: break
    rg,rd=residual(vgs,vds)
    return {"vgs_v":vgs,"vds_v":vds,"gate_residual_c":rg,"drain_residual_c":rd,
            "iterations":iteration,"converged":False}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--vgs-old",type=float,default=0.0); ap.add_argument("--vds-old",type=float,default=24.0)
    ap.add_argument("--dt",type=float,default=1e-9); ap.add_argument("--drive",type=float,default=8.0)
    ap.add_argument("--rg",type=float,default=5.0); ap.add_argument("--il",type=float,default=1.0)
    ap.add_argument("--temp-c",type=float,default=25.0); ap.add_argument("--diode-clamp",type=float,default=24.8)
    ap.add_argument("--out")
    a=ap.parse_args()
    result=solve_charge_step(a.vgs_old,a.vds_old,a.dt,a.drive,a.rg,a.il,a.temp_c,a.diode_clamp)
    data=json.dumps(result,indent=2)
    if a.out: open(a.out,"w").write(data+"\\n")
    else: print(data)
if __name__=="__main__": main()
