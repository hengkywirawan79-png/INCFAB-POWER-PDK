import pathlib,sys,unittest,math
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"scripts"))
from simulate_pmos002_m26 import recovery_state_step,implicit_inductor_step,energy_diagnostics,simulate,validate_config
class Milestone26Tests(unittest.TestCase):
 def test_recovery_accumulates_and_decays(self):
  q,i=recovery_state_step(0.0,2.0,10e-9,0.0,100e-9)
  self.assertAlmostEqual(q,20e-9)
  q2,irr=recovery_state_step(q,0.0,10e-9,0.0,100e-9)
  self.assertAlmostEqual(irr,q/100e-9)
  self.assertLess(q2,q)
 def test_implicit_inductor_update_is_bounded(self):
  x=implicit_inductor_step(1.0,24.0,10.0,0.2,100e-6,1e-6)
  self.assertGreaterEqual(x,0.0); self.assertLess(x,2.0)
 def test_energy_residual(self):
  r=energy_diagnostics(10,2,1,3,4)
  self.assertAlmostEqual(r["partial_residual_j"],0.0)
 def test_integrated_short_run(self):
  r=simulate({"time_step_s":2e-9,"stop_time_s":40e-9,"gate_on_time_s":5e-9,"gate_off_time_s":30e-9})
  self.assertEqual(r["status"],"milestone_26_reduced_order_candidate")
  self.assertLessEqual(r["max_abs_charge_residual_c"],1e-13)
  self.assertIn("partial_residual_j",r["energy_diagnostics"])
 def test_invalid_recovery_inputs(self):
  with self.assertRaises(ValueError): recovery_state_step(-1,0,1e-9,0,1e-7)
if __name__=="__main__": unittest.main()
