import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from analyze_pmos002_package import analyze
class PackageParasiticTests(unittest.TestCase):
 def setUp(self):
  self.cfg={"bus_voltage_v":48,"drain_current_a":10,"drain_current_slew_a_per_s":1e8,"gate_current_a":1,"gate_current_slew_a_per_s":1e7,"gate_drive_voltage_v":10,"packages":[{"name":"pkgA","drain_resistance_ohm":.01,"source_resistance_ohm":.01,"gate_resistance_ohm":.5,"drain_inductance_h":5e-9,"source_inductance_h":2e-9,"gate_inductance_h":1e-9}]}
 def test_inductive_overshoot(self):
  r=analyze(self.cfg)["results"][0];self.assertAlmostEqual(r["drain_inductive_overshoot_candidate_v"],.5);self.assertAlmostEqual(r["estimated_peak_vds_v"],48.6)
 def test_more_inductance_increases_overshoot(self):
  c=self.cfg.copy();c["packages"]=[dict(self.cfg["packages"][0],drain_inductance_h=10e-9)]
  self.assertGreater(analyze(c)["results"][0]["estimated_peak_vds_v"],analyze(self.cfg)["results"][0]["estimated_peak_vds_v"])
 def test_missing_package_field_rejected(self):
  c=self.cfg.copy();c["packages"]=[{"name":"bad"}]
  with self.assertRaises(ValueError):analyze(c)
 def test_negative_inductance_rejected(self):
  c=self.cfg.copy();c["packages"]=[dict(self.cfg["packages"][0],gate_inductance_h=-1e-9)]
  with self.assertRaises(ValueError):analyze(c)
if __name__=="__main__":unittest.main()
