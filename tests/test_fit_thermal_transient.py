import math
import unittest
from scripts.fit_thermal_transient import fit

class ThermalTransientTests(unittest.TestCase):
    def test_recovers_synthetic_one_pole(self):
        rth=2.5; tau=0.8; power=4.0
        rows=[(t,power*rth*(1-math.exp(-t/tau)),power) for t in (0.02,0.05,0.1,0.2,0.4,0.8,1.5,3.0)]
        result=fit(rows)
        self.assertAlmostEqual(result["thermal_resistance_c_per_w"],rth,delta=0.03)
        self.assertAlmostEqual(result["thermal_time_constant_s"],tau,delta=0.03)
        self.assertAlmostEqual(result["thermal_capacitance_j_per_c"],tau/rth,delta=0.04)

    def test_rejects_variable_power(self):
        with self.assertRaises(ValueError):
            fit([(0,0,2),(1,1,2),(2,2,3),(3,3,3)])

    def test_rejects_nonmonotonic_time(self):
        with self.assertRaises(ValueError):
            fit([(0,0,2),(1,1,2),(0.5,1.2,2),(3,2,2)])

if __name__=="__main__": unittest.main()
