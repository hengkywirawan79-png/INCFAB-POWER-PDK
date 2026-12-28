#!/usr/bin/env python3
"""Run timestep-halving convergence checks for the PMOS-002 Milestone 26 model."""
from __future__ import annotations
import argparse,json,math
from pathlib import Path
from simulate_pmos002_m26 import simulate,validate_config

METRICS=("bus_input_energy_j","channel_energy_j","diode_loss_energy_j",
         "load_resistor_energy_j","peak_vds_v","peak_inductor_current_a","peak_temperature_c")
def compare(a,b):
 out={}
 for key in METRICS:
  x,y=a[key],b[key]
  out[key]={"coarse":x,"fine":y,"absolute_difference":abs(y-x),
            "relative_difference":abs(y-x)/max(abs(y),1e-30)}
 return out

def run_convergence(config=None,levels=3,tolerance=0.05):
 if levels<2: raise ValueError("levels must be at least 2")
 if not math.isfinite(tolerance) or tolerance<0: raise ValueError("tolerance must be finite and non-negative")
 base=validate_config(config or {})
 reports=[]
 for i in range(levels):
  cfg=base.copy(); cfg["time_step_s"]=base["time_step_s"]/(2**i)
  result=simulate(cfg)
  reports.append({"level":i,"time_step_s":cfg["time_step_s"],
                  **{k:result[k] for k in METRICS},
                  "max_abs_charge_residual_c":result["max_abs_charge_residual_c"],
                  "partial_energy_residual_j":result["energy_diagnostics"]["partial_residual_j"]})
 pairs=[]
 for i in range(len(reports)-1):
  comp=compare(reports[i],reports[i+1])
  worst=max(v["relative_difference"] for v in comp.values())
  pairs.append({"from_level":i,"to_level":i+1,"metrics":comp,
                "worst_relative_difference":worst,"within_tolerance":worst<=tolerance})
 return {"status":"numerical_convergence_assessment_only","tolerance":tolerance,
         "levels":reports,"comparisons":pairs,
         "converged":bool(pairs) and all(x["within_tolerance"] for x in pairs),
         "warning":"Numerical convergence does not establish physical accuracy, model validity, energy conservation or silicon correlation."}

def main():
 ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("config",nargs="?")
 ap.add_argument("--levels",type=int,default=3); ap.add_argument("--tolerance",type=float,default=0.05)
 ap.add_argument("--out",default="pmos002_convergence.json")
 a=ap.parse_args(); cfg=json.loads(Path(a.config).read_text()) if a.config else {}
 result=run_convergence(cfg,a.levels,a.tolerance)
 Path(a.out).write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,indent=2))
if __name__=="__main__": main()
