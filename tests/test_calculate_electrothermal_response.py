import math
import unittest
from scripts.calculate_electrothermal_response import calculate

class ElectrothermalResponseTests(unittest.TestCase):
    def test_constant_power_one_branch_matches_analytic_step(self):
        rth=2.0; tau=0.5; power=3.0; t=0.25
        result=calculate([(0, power),(t,power)],[{"rth_c_per_w":rth,"tau_s":tau}],ambient_c=25)
        expected=power*rth*(1-math.exp(-t/tau))
        self.assertAlmostEqual(result["samples"][1]["temperature_rise_c"],expected,places=10)
        self.assertAlmostEqual(result["samples"][1]["junction_temperature_c"],25+expected,places=10)

    def test_two_foster_branches_add(self):
        result=calculate([(0,2),(1,2)],[{"rth_c_per_w":1,"tau_s":1},{"rth_c_per_w":2,"tau_s":2}])
        expected=2*(1-math.exp(-1))+4*(1-math.exp(-0.5))
        self.assertAlmostEqual(result["samples"][1]["temperature_rise_c"],expected,places=10)

    def test_rejects_nonmonotonic_time(self):
        with self.assertRaises(ValueError):
            calculate([(0,1),(2,1),(1,1)],[{"rth_c_per_w":1,"tau_s":1}])

    def test_rejects_invalid_branch(self):
        with self.assertRaises(ValueError):
            calculate([(0,1),(1,1)],[{"rth_c_per_w":0,"tau_s":1}])

if __name__=="__main__": unittest.main()
