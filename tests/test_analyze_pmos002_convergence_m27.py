import pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from analyze_pmos002_convergence_m27 import run_convergence
from simulate_pmos002_m26 import validate_config
class M27Tests(unittest.TestCase):
 def test_removed_recovery_parameter_no_longer_required(self):
  c=validate_config({})
  self.assertNotIn("recovery_charge_per_amp_s",c)
 def test_rejects_single_level(self):
  with self.assertRaises(ValueError): run_convergence({},levels=1)
 def test_rejects_negative_tolerance(self):
  with self.assertRaises(ValueError): run_convergence({},levels=2,tolerance=-0.1)
 def test_report_schema_with_short_run(self):
  r=run_convergence({"time_step_s":2e-9,"stop_time_s":20e-9,
                     "gate_on_time_s":5e-9,"gate_off_time_s":15e-9},
                    levels=2,tolerance=1.0)
  self.assertEqual(r["status"],"numerical_convergence_assessment_only")
  self.assertEqual(len(r["levels"]),2)
  self.assertIn("worst_relative_difference",r["comparisons"][0])
if __name__=="__main__":unittest.main()
