import pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"scripts"))
from simulate_pmos002_integrated import simulate,validate_config

class CoupledThermalTests(unittest.TestCase):
 def test_multibranch_foster_feedback_report(self):
  cfg={"time_step_s":2e-9,"stop_time_s":40e-9,"gate_on_time_s":5e-9,"gate_off_time_s":30e-9,
       "thermal_branches":[{"rth_c_per_w":10.0,"tau_s":1e-7},{"rth_c_per_w":5.0,"tau_s":1e-6}]}
  r=simulate(cfg)
  self.assertEqual(len(r["thermal_network"]),2)
  self.assertEqual(len(r["peak_thermal_branch_rises_c"]),2)
  self.assertGreaterEqual(r["peak_temperature_c"],25.0)
  self.assertIn("thermal_branch_rises_c",r["points"][-1])
 def test_rejects_invalid_thermal_branch(self):
  with self.assertRaises(ValueError): validate_config({"thermal_branches":[{"rth_c_per_w":1}]})
  with self.assertRaises(ValueError): validate_config({"thermal_branches":[{"rth_c_per_w":-1,"tau_s":1e-3}]})
if __name__=="__main__":unittest.main()
