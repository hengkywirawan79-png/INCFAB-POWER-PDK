import csv
import math
import tempfile
import unittest
from pathlib import Path
from scripts.fit_power_curves import fit_capacitance, fit_diode, read_rows, analyze

class CurveFitTests(unittest.TestCase):
    def test_capacitance_recovers_synthetic_curve(self):
        pts = [(v, 2e-9/(1+v/2.0)**0.5) for v in (0, 1, 3, 8, 15)]
        fit = fit_capacitance(pts)
        self.assertAlmostEqual(fit["C0_F"], 2e-9, delta=2e-10)
        self.assertGreater(fit["VJ_V"], 0)
        self.assertGreater(fit["M"], 0)

    def test_diode_recovers_ideality_near_one(self):
        temp = 25.0
        vt = 1.380649e-23*(temp+273.15)/1.602176634e-19
        pts = [(v, 1e-9*math.exp(v/(1.15*vt)), temp) for v in (0.42, 0.46, 0.50, 0.54)]
        fit = fit_diode(pts)
        self.assertAlmostEqual(fit["IS_A"], 1e-9, delta=1e-10)
        self.assertAlmostEqual(fit["N"], 1.15, delta=1e-8)

    def test_rejects_mixed_temperature(self):
        with self.assertRaises(ValueError):
            fit_diode([(0.5, 0.01, 25), (0.55, 0.02, 25), (0.6, 0.03, 50)])

    def test_csv_integration_with_three_points_per_curve(self):
        header = ["measurement_type","voltage_v","current_a","capacitance_f","temperature_c"]
        rows = [
            ["ciss",0,"",2e-9,25],["ciss",2,"",1.2e-9,25],["ciss",5,"",0.8e-9,25],
            ["diode_forward",0.45,0.001,"",25],
            ["diode_forward",0.50,0.006,"",25],
            ["diode_forward",0.55,0.03,"",25],
        ]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td)/"measured.csv"
            with path.open("w",newline="",encoding="utf-8") as f:
                writer=csv.writer(f); writer.writerow(header); writer.writerows(rows)
            report=analyze(read_rows(path))
        self.assertIn("ciss",report["capacitance"])
        self.assertIsNotNone(report["body_diode"])

if __name__ == "__main__":
    unittest.main()
