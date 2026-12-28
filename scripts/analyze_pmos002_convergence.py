#!/usr/bin/env python3
"""Timestep-refinement study for the PMOS-002 reduced circuit solver."""
import argparse, json, math
from pathlib import Path
from simulate_pmos002_circuit import simulate, _cfg

METRICS=("channel_energy_j","peak_drain_voltage_v","peak_inductor_current_a",
         "peak_device_power_w","peak_temperature_c")

def analyze(config=None,levels=3,tolerance_pct=None):
    if levels<2: raise ValueError("levels must be at least 2")
    if tolerance_pct is not None and (not math.isfinite(tolerance_pct) or tolerance_pct<0):
        raise ValueError("tolerance_pct must be finite and non-negative")
    base=_cfg(config)
    runs=[]
    for index in range(levels):
        cfg=base.copy()
        cfg["time_step_s"]=base["time_step_s"]/(2**index)
        result=simulate(cfg)
        runs.append({"time_step_s":cfg["time_step_s"],
                     **{key:result[key] for key in METRICS}})
    comparisons=[]
    for coarse,fine in zip(runs,runs[1:]):
        errors={}
        for key in METRICS:
            denominator=max(abs(fine[key]),1e-30)
            errors[key]={"absolute_difference":abs(fine[key]-coarse[key]),
                         "relative_difference_pct":100*abs(fine[key]-coarse[key])/denominator}
        comparisons.append({"coarse_time_step_s":coarse["time_step_s"],
                            "fine_time_step_s":fine["time_step_s"],"metrics":errors})
    final_errors=comparisons[-1]["metrics"]
    max_error=max(v["relative_difference_pct"] for v in final_errors.values())
    passed=(tolerance_pct is not None and max_error<=tolerance_pct)
    return {"status":"NUMERICAL_TOLERANCE_MET" if passed else
            ("TOLERANCE_NOT_MET_OR_NOT_SET" if tolerance_pct is not None else "REVIEW_REQUIRED_NO_TOLERANCE"),
            "method":"successive timestep halving; compare scalar output metrics",
            "levels":runs,"successive_comparisons":comparisons,
            "finest_pair_max_relative_difference_pct":max_error,
            "tolerance_pct":tolerance_pct,
            "limitations":["A small difference between the last two steps is not proof of physical accuracy.",
              "Explicit solver clipping and simplified device physics can mask numerical error.",
              "No independent ngspice comparison, energy conservation proof or measured-data validation is performed.",
              "Peak metrics can be sensitive to event timing and sampling resolution."]}
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config",nargs="?")
    ap.add_argument("--levels",type=int,default=3)
    ap.add_argument("--tolerance-pct",type=float)
    ap.add_argument("--out",default="pmos002_convergence.json")
    a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text()) if a.config else {}
    report=analyze(cfg,a.levels,a.tolerance_pct)
    Path(a.out).write_text(json.dumps(report,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(report,indent=2))
if __name__=="__main__": main()
