import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from analyze_pmos002_gate_driver import analyze
class GateDriverTests(unittest.TestCase):
 def setUp(self):self.cfg={"drive_voltage_v":10,"total_gate_charge_c":80e-9,"miller_charge_c":25e-9,"driver_resistance_ohm":2,"internal_gate_resistance_ohm":1,"switching_frequency_hz":100e3,"drain_voltage_v":48,"drain_current_a":5,"external_gate_resistance_sweep_ohm":[0,5,10]}
 def test_sweep_resistance_tradeoff(self):
  r=analyze(self.cfg)["sweep"]
  self.assertGreater(r[0]["peak_gate_current_candidate_a"],r[1]["peak_gate_current_candidate_a"])
  self.assertLess(r[0]["miller_interval_candidate_s"],r[1]["miller_interval_candidate_s"])
  self.assertGreater(r[2]["combined_loss_candidate_w"],0)
 def test_qgd_cannot_exceed_qg(self):
  c=self.cfg.copy();c["miller_charge_c"]=100e-9
  with self.assertRaises(ValueError):analyze(c)
 def test_nonpositive_drive_rejected(self):
  c=self.cfg.copy();c["drive_voltage_v"]=0
  with self.assertRaises(ValueError):analyze(c)
if __name__=="__main__":unittest.main()
