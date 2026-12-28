import pathlib,sys,unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"scripts"))
from analyze_pmos002_soa import analyze
class SOAScreenTests(unittest.TestCase):
 def setUp(self): self.rows=[{"time_s":0,"vds_v":10,"id_a":2,"temp_c":30},{"time_s":1e-6,"vds_v":20,"id_a":3,"temp_c":45}]
 def test_peak_energy_and_limits(self):
  r=analyze(self.rows,{"vds_limit_v":15,"id_limit_a":4,"power_limit_w":50,"energy_limit_j":1e-3,"temp_limit_c":50})
  self.assertAlmostEqual(r["metrics"]["peak_power_w"],60)
  self.assertAlmostEqual(r["metrics"]["integrated_vds_id_energy_j"],50e-6)
  self.assertEqual(r["checks"][0]["status"],"exceeds_candidate_limit")
 def test_avalanche_candidate_energy(self):
  r=analyze(self.rows,{"avalanche_voltage_v":12})
  self.assertGreater(r["metrics"]["avalanche_excess_energy_candidate_j"],0)
 def test_rejects_nonmonotonic_time(self):
  with self.assertRaises(ValueError): analyze([self.rows[1],self.rows[0]],{})
 def test_temperature_limit_requires_temperature(self):
  r=analyze([{"time_s":0,"vds_v":1,"id_a":1}],{"temp_limit_c":100})
  self.assertEqual(r["checks"][0]["status"],"not_evaluable")
if __name__=="__main__":unittest.main()
