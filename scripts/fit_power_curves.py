#!/usr/bin/env python3
"""Fit candidate capacitance and body-diode curves from measured CSV data.

This is a transparent empirical extraction aid, not a calibrated VDMOS model.
"""
import argparse
import csv
import json
import math
from pathlib import Path

K_B = 1.380649e-23
Q_E = 1.602176634e-19

def read_rows(path):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = {"measurement_type", "voltage_v", "current_a", "capacitance_f", "temperature_c"}
        if not reader.fieldnames or not required.issubset(reader.fieldnames):
            raise ValueError("CSV must include: " + ", ".join(sorted(required)))
        rows = []
        for line, row in enumerate(reader, 2):
            kind = (row["measurement_type"] or "").strip().lower()
            if kind not in {"ciss", "coss", "crss", "diode_forward"}:
                continue
            def number(key):
                raw = (row.get(key) or "").strip()
                try:
                    value = float(raw) if raw else None
                except ValueError as exc:
                    raise ValueError(f"Invalid {key} on line {line}") from exc
                if value is not None and not math.isfinite(value):
                    raise ValueError(f"Non-finite {key} on line {line}")
                return value
            rows.append({"kind": kind, "voltage": number("voltage_v"),
                         "current": number("current_a"), "cap": number("capacitance_f"),
                         "temp": number("temperature_c"), "line": line})
    return rows

def fit_capacitance(points):
    """Fit C(V)=C0/(1+V/VJ)^M by bounded grid search in log space."""
    if len(points) < 3:
        raise ValueError("Each capacitance curve needs at least three points")
    pts = sorted(points)
    if any(v < 0 or c <= 0 for v, c in pts) or len({v for v, _ in pts}) != len(pts):
        raise ValueError("Capacitance requires unique non-negative voltages and positive values")
    best = None
    for j in range(1, 401):
        vj = 0.05 * (1.05 ** j)
        for m_i in range(2, 61):
            m = m_i / 40.0
            factors = [(1.0 + v / vj) ** (-m) for v, _ in pts]
            c0 = sum(c * f for (_, c), f in zip(pts, factors)) / sum(f*f for f in factors)
            errors = [math.log(c0*f/c) for (_, c), f in zip(pts, factors)]
            score = sum(e*e for e in errors) / len(errors)
            if best is None or score < best[0]:
                best = (score, c0, vj, m)
    return {"C0_F": best[1], "VJ_V": best[2], "M": best[3],
            "log_rmse": math.sqrt(best[0]), "sample_count": len(pts),
            "status": "EMPIRICAL_CURVE_FIT_CANDIDATE"}

def fit_diode(points):
    """Fit ln(I)=ln(Is)+V/(n*Vt) using positive forward-current samples."""
    if len(points) < 3:
        raise ValueError("Diode fit needs at least three forward-current points")
    temps = {round(t, 6) for _, _, t in points}
    if len(temps) != 1:
        raise ValueError("Fit one diode temperature per dataset")
    pts = [(v, i) for v, i, _ in points if i > 0]
    if len(pts) < 3:
        raise ValueError("Diode fit needs at least three positive current points")
    xs = [v for v, _ in pts]
    ys = [math.log(i) for _, i in pts]
    xm, ym = sum(xs)/len(xs), sum(ys)/len(ys)
    denom = sum((x-xm)**2 for x in xs)
    if denom == 0:
        raise ValueError("Diode voltage points must not all be identical")
    slope = sum((x-xm)*(y-ym) for x, y in zip(xs, ys)) / denom
    intercept = ym - slope*xm
    if slope <= 0:
        raise ValueError("Forward diode current must increase with voltage")
    temp_k = next(iter(temps)) + 273.15
    vt = K_B * temp_k / Q_E
    n = 1.0 / (slope * vt)
    residual = [y - (intercept+slope*x) for x, y in zip(xs, ys)]
    return {"IS_A": math.exp(intercept), "N": n, "temperature_c": temp_k-273.15,
            "log_current_rmse": math.sqrt(sum(r*r for r in residual)/len(residual)),
            "sample_count": len(pts), "status": "EMPIRICAL_CURVE_FIT_CANDIDATE"}

def analyze(rows):
    result = {"status": "CANDIDATE_EXTRACTION_NOT_DEVICE_QUALIFICATION",
              "capacitance": {}, "body_diode": None,
              "limitations": [
                  "Capacitance fit is an empirical single-junction power-law approximation, not a guaranteed ngspice VDMOS mapping.",
                  "Diode fit uses the ideal exponential region; series resistance, high-current effects and reverse recovery are not fitted.",
                  "No fixture-parasitic de-embedding, uncertainty weighting or held-out validation is performed.",
                  "Use one device and one temperature per dataset; retain raw instrument data.",
                  "Synthetic data must never be represented as measured silicon data."
              ]}
    for kind in ("ciss", "coss", "crss"):
        group = [r for r in rows if r["kind"] == kind]
        if group:
            if any(r["voltage"] is None or r["cap"] is None for r in group):
                raise ValueError(f"{kind} rows require voltage_v and capacitance_f")
            result["capacitance"][kind] = fit_capacitance([(r["voltage"], r["cap"]) for r in group])
    diode = [r for r in rows if r["kind"] == "diode_forward"]
    if diode:
        if any(r["voltage"] is None or r["current"] is None or r["temp"] is None for r in diode):
            raise ValueError("diode_forward rows require voltage_v, current_a and temperature_c")
        result["body_diode"] = fit_diode([(r["voltage"], r["current"], r["temp"]) for r in diode])
    if not result["capacitance"] and result["body_diode"] is None:
        raise ValueError("No supported capacitance or diode rows found")
    return result

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path)
    ap.add_argument("--out", type=Path, default=Path("power_curve_fit.json"))
    args = ap.parse_args()
    report = analyze(read_rows(args.csv))
    args.out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))

if __name__ == "__main__":
    main()
