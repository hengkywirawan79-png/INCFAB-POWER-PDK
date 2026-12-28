import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from optimize_pmos002_switching import optimize
class SwitchingOptimizationTests(unittest.TestCase):
 def setUp(self):self.cfg={"total_gate_charge_c":80e-9,"miller_charge_c":25e-9,"driver_resistance_ohm":2,"internal_gate_resistance_ohm":1,"drain_voltage_v":48,"drive_voltage_v":[8,10],"switching_frequency_hz":[50e3,100e3],"drain_current_a":[2,5],"external_gate_resistance_ohm":[0,5]}
 def test_cartesian_sweep_and_best(self):
  r=optimize(self.cfg);self.assertEqual(r["combination_count"],16);self.assertIsNotNone(r["best_candidate"])
  self.assertEqual(r["feasible_count"],16)
 def test_constraints_filter_candidates(self):
  c=self.cfg.copy();c["max_transition_time_s"]=1e-6;c["max_gate_current_a"]=1.0
  r=optimize(c);self.assertLess(r["feasible_count"],r["combination_count"])
 def test_no_feasible_candidate(self):
  c=self.cfg.copy();c["max_total_loss_w"]=1e-12
  self.assertIsNone(optimize(c)["best_candidate"])
 def test_invalid_sweep_rejected(self):
  c=self.cfg.copy();c["switching_frequency_hz"]=[]
  with self.assertRaises(ValueError):optimize(c)
if __name__=="__main__":unittest.main()
