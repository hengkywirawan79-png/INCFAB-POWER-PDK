import pathlib,sys,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from analyze_pmos002_energy_ledger import analyze
class EnergyLedgerTests(unittest.TestCase):
 def row(self,t): return {"time_s":t,"bus_voltage_v":10,"bus_current_a":2,
  "gate_drive_v":5,"gate_current_a":0.2,"vds_v":4,"ids_a":1,
  "diode_voltage_v":0.7,"diode_current_a":0.1,"load_voltage_v":3,
  "load_current_a":1,"inductor_current_a":2,"qoss_c":t*1e-3,"qgate_c":t*2e-3}
 def test_integrates_power_and_reports_energy_terms(self):
  r=analyze([self.row(0),self.row(1)],0.5)
  self.assertAlmostEqual(r["energy_j"]["bus_input"],20)
  self.assertAlmostEqual(r["energy_j"]["gate_driver_input"],1)
  self.assertIn("output_charge_path_integral",r["energy_j"])
  self.assertIn("normalized_residual",r)
 def test_inductor_energy_change(self):
  a,b=self.row(0),self.row(1); b["inductor_current_a"]=4
  r=analyze([a,b],0.5)
  self.assertAlmostEqual(r["energy_j"]["inductor_stored_change"],3)
 def test_rejects_nonmonotonic_time(self):
  with self.assertRaises(ValueError): analyze([self.row(1),self.row(0)],1)
 def test_rejects_single_sample(self):
  with self.assertRaises(ValueError): analyze([self.row(0)],1)
 def test_rejects_invalid_inductance(self):
  with self.assertRaises(ValueError): analyze([self.row(0),self.row(1)],0)
if __name__=="__main__":unittest.main()
