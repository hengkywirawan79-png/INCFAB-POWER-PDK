#!/usr/bin/env python3
"""Fit a transparent square-law DC MOSFET approximation to measured CSV data.

This is an extraction scaffold, not a replacement for ngspice VDMOS fitting.
Only beta, VTO and channel-length modulation lambda are fitted.
"""
import argparse, csv, json, math
from pathlib import Path

REQUIRED = {"measurement_type", "vgs_v", "vds_v", "id_a"}

def predict(vgs, vds, beta, vto, lam):
    overdrive = max(vgs - vto, 0.0)
    vds = max(vds, 0.0)
    if overdrive <= 0 or vds <= 0:
        return 0.0
    if vds < overdrive:
        current = beta * (overdrive * vds - 0.5 * vds * vds)
    else:
        current = 0.5 * beta * overdrive * overdrive
    return current * (1.0 + lam * vds)

def load_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or not REQUIRED.issubset(reader.fieldnames):
            raise ValueError("CSV requires columns: " + ", ".join(sorted(REQUIRED)))
        rows = []
        for n, r in enumerate(reader, 2):
            try:
                row = {"type": r["measurement_type"].strip().lower(),
                       "vgs": float(r["vgs_v"]), "vds": float(r["vds_v"]),
                       "id": float(r["id_a"])}
            except (TypeError, ValueError):
                raise ValueError(f"Invalid numeric value on CSV line {n}")
            if row["type"] not in ("transfer", "output") or row["id"] < 0:
                raise ValueError(f"Invalid measurement type/current on line {n}")
            rows.append(row)
    if len(rows) < 6 or not any(r["type"] == "transfer" for r in rows) or not any(r["type"] == "output" for r in rows):
        raise ValueError("Need >=6 rows including both transfer and output measurements")
    return rows

def fit(rows):
    # Parameterization: beta in A/V^2, VTO in V, lambda in 1/V.
    max_vgs = max(r["vgs"] for r in rows)
    min_vgs = min(r["vgs"] for r in rows)
    max_i = max(r["id"] for r in rows)
    best = [max(max_i / max((max_vgs-min_vgs)**2, 1e-6), 1e-6), min_vgs, 0.02]
    def loss(p):
        beta, vto, lam = p
        if beta <= 0 or lam < 0 or vto >= max_vgs:
            return float("inf")
        return sum((predict(r["vgs"], r["vds"], *p)-r["id"])**2 for r in rows) / len(rows)
    steps = [best[0]*0.5, max((max_vgs-min_vgs)*0.2, 0.05), 0.05]
    score = loss(best)
    for _ in range(180):
        improved = False
        for j in range(3):
            for direction in (-1, 1):
                candidate = best.copy()
                candidate[j] += direction * steps[j]
                candidate[0] = max(candidate[0], 1e-9)
                candidate[2] = max(candidate[2], 0.0)
                s = loss(candidate)
                if s < score:
                    best, score, improved = candidate, s, True
        if not improved:
            steps = [x*0.55 for x in steps]
            if max(steps) < 1e-8:
                break
    return best, score

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path)
    ap.add_argument("--out", type=Path, default=Path("fit_report.json"))
    args = ap.parse_args()
    rows = load_rows(args.csv)
    params, mse = fit(rows)
    rmse = math.sqrt(mse)
    report = {
        "status": "EXPERIMENTAL_FIT_NOT_DEVICE_QUALIFICATION",
        "source_csv": str(args.csv),
        "sample_count": len(rows),
        "model": "INCFAB square-law DC approximation with channel-length modulation",
        "parameters": {"VTO_V": params[1], "BETA_A_PER_V2": params[0], "LAMBDA_PER_V": params[2]},
        "metrics": {"current_rmse_A": rmse, "current_mse_A2": mse},
        "limitations": ["No series resistance, self-heating, capacitance, body diode, breakdown, trapping or temperature model.",
                        "Do not copy these fitted values into a production VDMOS card without validation.",
                        "Use measured silicon data with traceable instrument, temperature and device metadata."]
    }
    args.out.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
