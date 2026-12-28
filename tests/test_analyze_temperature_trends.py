import unittest
from scripts.analyze_temperature_trends import analyze

class TemperatureTrendTests(unittest.TestCase):
    def test_rds_on_linear_temperature_trend(self):
        rows=[]
        for t,r in [(25,0.01),(75,0.012),(125,0.014)]:
            rows.append({"kind":"rds_on","temperature_c":t,"voltage_v":r*10,"current_a":10})
        result=analyze(rows)["rds_on"]
        self.assertAlmostEqual(result["slope_ohm_per_c"],0.00004,places=9)
        self.assertAlmostEqual(result["linear_coefficient_per_c"],0.004,places=6)

    def test_diode_compares_common_current(self):
        rows=[]
        for t,offset in [(25,0.70),(75,0.65),(125,0.60)]:
            for current,delta in [(1,0),(2,0.05),(4,0.10)]:
                rows.append({"kind":"diode_forward","temperature_c":t,
                             "voltage_v":offset+delta,"current_a":current})
        result=analyze(rows)["diode_forward"]
        self.assertAlmostEqual(result["comparison_current_a"],2)
        self.assertAlmostEqual(result["slope_v_per_c"],-0.001,places=8)

    def test_rejects_single_temperature(self):
        rows=[{"kind":"rds_on","temperature_c":25,"voltage_v":0.1,"current_a":10}]
        with self.assertRaises(ValueError): analyze(rows)

if __name__=="__main__": unittest.main()
