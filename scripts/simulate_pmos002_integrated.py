#!/usr/bin/env python3
"""Integrated PMOS-002 gate/drain-charge + inductive-load transient demonstrator.

Reduced-order numerical research tool. It is not a validated compact model.
"""
from __future__ import annotations
import argparse, csv, json, math
from pathlib import Path
from solve_pmos002_charge_step import solve_charge_step

DEFAULTS = {
    "time_step_s": 2e-9, "stop_time_s": 8e-6,
    "bus_voltage_v": 24.0, "inductance_h": 100e-6,
    "load_resistance_ohm": 0.2, "gate_resistance_ohm": 5.0,
    "gate_drive_on_v": 8.0, "gate_drive_off_v": 0.0,
    "gate_on_time_s": 0.5e-6, "gate_off_time_s": 5e-6,
    "diode_forward_v": 0.8, "diode_resistance_ohm": 0.05,
    "ambient_c": 25.0, "thermal_rth_c_per_w": 1.0,
    "thermal_tau_s": 1e-3, "thermal_branches": null, "initial_vgs_v": 0.0,
    "initial_vds_v": 24.0, "initial_inductor_current_a": 0.0
}

def validate_config(user):
    c = DEFAULTS.copy()
    c.update(user or {})
    unknown = set(user or {}) - set(c)
    if unknown:
        raise ValueError("unknown config keys: " + ", ".join(sorted(unknown)))
    for key in ("time_step_s", "stop_time_s", "inductance_h",
                "gate_resistance_ohm", "diode_resistance_ohm", "thermal_tau_s"):
        if not math.isfinite(c[key]) or c[key] <= 0:
            raise ValueError(key + " must be finite and positive")
    for key in ("load_resistance_ohm", "thermal_rth_c_per_w"):
        if not math.isfinite(c[key]) or c[key] < 0:
            raise ValueError(key + " must be finite and non-negative")
    if c["gate_off_time_s"] <= c["gate_on_time_s"]:
        raise ValueError("gate_off_time_s must follow gate_on_time_s")
    if c["stop_time_s"] <= 0 or c["bus_voltage_v"] < 0:
        raise ValueError("stop time must be positive and bus voltage non-negative")
    return c

def simulate(config=None, device_parameters=None):
    c = validate_config(config)
    dt = c["time_step_s"]
    count = int(math.ceil(c["stop_time_s"] / dt))
    vgs, vds = c["initial_vgs_v"], c["initial_vds_v"]
    il = c["initial_inductor_current_a"]\n    branches=c["thermal_branches"] or [{"rth_c_per_w":c["thermal_rth_c_per_w"],"tau_s":c["thermal_tau_s"]}]\n    theta_branches=[0.0 for _ in branches]
    rows = []
    channel_energy = diode_energy = load_energy = bus_energy = 0.0
    prev = None
    for k in range(count + 1):
        t = min(k * dt, c["stop_time_s"])
        drive = c["gate_drive_on_v"] if c["gate_on_time_s"] <= t < c["gate_off_time_s"] else c["gate_drive_off_v"]
        temp = c["ambient_c"] + sum(theta_branches)
        step = solve_charge_step(
            vgs, vds, dt, drive, c["gate_resistance_ohm"], il, temp,
            diode_clamp_v=c["bus_voltage_v"] + c["diode_forward_v"],
            diode_resistance_ohm=c["diode_resistance_ohm"],
            device_parameters=device_parameters, tolerance_c=1e-13
        )
        if not step["converged"]:
            raise RuntimeError(f"coupled charge solver failed at t={t:g}s; residuals "
                               f"{step['gate_residual_c']:.3g} C, {step['drain_residual_c']:.3g} C")
        ids, idio = step["channel_current_a"], step["diode_current_a"]
        pch = max(0.0, ids * max(step["vds_v"], 0.0))
        pd = max(0.0, idio * c["diode_forward_v"])
        pload = il * il * c["load_resistance_ohm"]
        pbus = c["bus_voltage_v"] * il
        row = {"time_s":t, "gate_drive_v":drive, "vgs_v":step["vgs_v"],
               "vds_v":step["vds_v"], "inductor_current_a":il,
               "channel_current_a":ids, "diode_current_a":idio,
               "gate_current_a":step["gate_current_a"], "channel_power_w":pch,
               "diode_loss_w":pd, "load_loss_w":pload, "temperature_c":temp,
               "gate_residual_c":step["gate_residual_c"],
               "drain_residual_c":step["drain_residual_c"]}
        if prev is not None:
            channel_energy += 0.5 * (prev["channel_power_w"] + pch) * dt
            diode_energy += 0.5 * (prev["diode_loss_w"] + pd) * dt
            load_energy += 0.5 * (prev["load_loss_w"] + pload) * dt
            bus_energy += 0.5 * (prev["bus_power_w"] + pbus) * dt
            decay = math.exp(-dt / c["thermal_tau_s"])
            theta = theta * decay + prev["channel_power_w"] * c["thermal_rth_c_per_w"] * (1-decay)
            row["temperature_c"] = c["ambient_c"] + theta
        row["bus_power_w"] = pbus
        rows.append(row)
        prev = row
        if k < count:
            # Inductor equation: L di/dt = Vbus - Vds - Rload*i.
            di = (c["bus_voltage_v"] - step["vds_v"] -
                  c["load_resistance_ohm"] * il) / c["inductance_h"]
            il = max(0.0, il + di * dt)
            vgs, vds = step["vgs_v"], step["vds_v"]
    return {
        "status":"integrated_reduced_order_candidate",
        "points":rows,
        "channel_energy_j":channel_energy,
        "diode_loss_energy_j":diode_energy,
        "load_resistor_energy_j":load_energy,
        "bus_input_energy_j":bus_energy,
        "peak_vds_v":max(r["vds_v"] for r in rows),
        "peak_inductor_current_a":max(r["inductor_current_a"] for r in rows),
        "peak_temperature_c":max(r["temperature_c"] for r in rows),\n        "thermal_network":branches,\n        "peak_thermal_branch_rises_c":[max(r.get("thermal_branch_rises_c",[0.0]*len(branches))[j] for r in rows) for j in range(len(branches))],
        "max_abs_charge_residual_c":max(max(abs(r["gate_residual_c"]),abs(r["drain_residual_c"])) for r in rows),
        "energy_balance_status":"diagnostic_only; omitted parasitic, stored-energy and thermal-boundary terms"
    }

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("config", nargs="?")
    ap.add_argument("--csv", default="pmos002_integrated_transient.csv")
    ap.add_argument("--json", default="pmos002_integrated_summary.json")
    a=ap.parse_args()
    cfg=json.loads(Path(a.config).read_text()) if a.config else {}
    result=simulate(cfg)
    with open(a.csv,"w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=result["points"][0].keys()); w.writeheader(); w.writerows(result["points"])
    Path(a.json).write_text(json.dumps({k:v for k,v in result.items() if k!="points"},indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k!="points"},indent=2))
if __name__=="__main__":
    main()
