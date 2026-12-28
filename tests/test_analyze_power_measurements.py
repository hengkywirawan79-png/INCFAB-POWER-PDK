import unittest
from scripts.analyze_power_measurements import analyze

class MeasurementAnalysisTests(unittest.TestCase):
    def test_rds_on_median(self):
        report=analyze({"rds_on":[
            {"voltage_v":0.1,"current_a":10.0},
            {"voltage_v":0.2,"current_a":10.0},
            {"voltage_v":0.3,"current_a":10.0}]})
        self.assertAlmostEqual(report["extraction"]["RDS_ON_MEDIAN_OHM"],0.02)

    def test_qrr_trapezoid(self):
        report=analyze({"diode_reverse_recovery":[
            {"time_s":0.0,"current_a":0.0},
            {"time_s":1e-6,"current_a":-2.0},
            {"time_s":2e-6,"current_a":0.0}]})
        self.assertAlmostEqual(report["extraction"]["QRR_ABS_INTEGRAL_C"],2e-6)

    def test_capacitance_curve_preserved(self):
        report=analyze({"coss":[
            {"voltage_v":20.0,"capacitance_f":2e-9},
            {"voltage_v":10.0,"capacitance_f":4e-9}]})
        self.assertEqual(report["measurements"]["coss"][0]["vds_v"],10.0)

if __name__=="__main__": unittest.main()
