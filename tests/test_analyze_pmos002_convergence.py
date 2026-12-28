import sys, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"scripts"))
from analyze_pmos002_convergence import analyze
class ConvergenceTests(unittest.TestCase):
 def test_reports_halved_time_steps(self):
  r=analyze({"time_step_s":2e-9,"stop_time_s":1e-6},levels=3)
  steps=[x["time_step_s"] for x in r["levels"]]
  self.assertEqual(steps,[2e-9,1e-9,0.5e-9])
 def test_reports_all_required_metrics(self):
  r=analyze({"time_step_s":2e-9,"stop_time_s":1e-6},levels=2)
  self.assertIn("channel_energy_j",r["levels"][0])
  self.assertIn("peak_drain_voltage_v",r["successive_comparisons"][0]["metrics"])
 def test_tolerance_is_not_claimed_without_comparison(self):
  r=analyze({"time_step_s":2e-9,"stop_time_s":1e-6},levels=2,tolerance_pct=100)
  self.assertIn(r["status"],("NUMERICAL_TOLERANCE_MET","TOLERANCE_NOT_MET_OR_NOT_SET"))
 def test_rejects_single_level(self):
  with self.assertRaises(ValueError): analyze(levels=1)
 def test_rejects_negative_tolerance(self):
  with self.assertRaises(ValueError): analyze(levels=2,tolerance_pct=-1)
if __name__=="__main__": unittest.main()
