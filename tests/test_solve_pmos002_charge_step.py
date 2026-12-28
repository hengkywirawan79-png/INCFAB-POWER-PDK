import sys, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from solve_pmos002_charge_step import solve_charge_step

class CoupledChargeStepTests(unittest.TestCase):
    def test_simultaneous_gate_and_drain_charge_balance(self):
        r=solve_charge_step(0.0,24.0,1e-9,8.0,5.0,1.0,diode_clamp_v=24.8)
        self.assertTrue(r["converged"],r)
        self.assertLessEqual(abs(r["gate_residual_c"]),1e-14)
        self.assertLessEqual(abs(r["drain_residual_c"]),1e-14)
        self.assertGreater(r["vgs_v"],0)
        self.assertGreaterEqual(r["vds_v"],0)
    def test_gate_drive_changes_gate_solution(self):
        low=solve_charge_step(0,24,1e-9,4,5,0)
        high=solve_charge_step(0,24,1e-9,8,5,0)
        self.assertTrue(low["converged"],low)
        self.assertTrue(high["converged"],high)
        self.assertGreater(high["vgs_v"],low["vgs_v"])
    def test_invalid_timestep_rejected(self):
        with self.assertRaises(ValueError):
            solve_charge_step(0,24,0,8,5,1)
if __name__=="__main__": unittest.main()
