import math,sys,tempfile,csv,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from extract_pmos002_reverse_recovery import analyze_event,load_csv,analyze

class RecoveryTests(unittest.TestCase):
 def test_qrr_trapezoid_and_exponential_tail(self):
  pts=[(0,0),(1e-9,1),(2e-9,0.8),(3e-9,0.64),(4e-9,0.512),(5e-9,0.4096)]
  r=analyze_event(pts,25)
  self.assertGreater(r["qrr_c"],0)
  self.assertAlmostEqual(r["recovery_tail_tau_s"],-1e-9/math.log(0.8),delta=1e-10)
  self.assertEqual(r["peak_reverse_current_a"],1)
 def test_analyze_temp_trend(self):
  groups={"a":{"temperature_c":25,"points":[(0,0),(1e-9,1),(2e-9,.5),(3e-9,.2)]},
          "b":{"temperature_c":75,"points":[(0,0),(1e-9,2),(2e-9,1),(3e-9,.4)]}}
  r=analyze(groups); self.assertIn("qrr_c",r["temperature_trends"])
 def test_requires_four_unique_samples(self):
  with self.assertRaises(ValueError): analyze_event([(0,0),(1,1),(1,0)],25)
 def test_csv_load(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/"x.csv"
   p.write_text("event_id,temperature_c,time_s,reverse_current_a\ne1,25,0,0\ne1,25,1e-9,1\ne1,25,2e-9,.5\ne1,25,3e-9,.2\n")
   self.assertIn("e1",load_csv(p))
if __name__=="__main__": unittest.main()
