import math,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from fit_pmos002_capacitance import fit_curve, analyze

class CapFitTests(unittest.TestCase):
 def test_fits_synthetic_curve_residual(self):
  pts=[(v,3e-10+1.7e-9/(1+v/4.0)**0.8) for v in (0,0.5,1.5,3,6,10,18)]
  fit=fit_curve(pts,grid_counts={"floor":7,"c0":9,"vj":25,"m":19})
  self.assertLess(fit["log_rmse"],0.08)
  self.assertGreater(fit["c_floor_f"],0)
  self.assertGreater(fit["c0_f"],0)
 def test_analyze_separates_cgd_cds(self):
  rows=[("cgd",v,1e-10+1e-9/(1+v/3)**0.7) for v in (0,1,2,4,8)]
  rows += [("cds",v,2e-10+2e-9/(1+v/6)**0.6) for v in (0,1,2,4,8)]
  result=analyze(rows,{"grid_counts":{"floor":5,"c0":7,"vj":15,"m":11}})
  self.assertEqual(set(result["curves"]),{"cgd","cds"})
 def test_rejects_insufficient_points(self):
  with self.assertRaises(ValueError): fit_curve([(0,1e-9),(1,8e-10),(2,6e-10)])
 def test_rejects_duplicate_voltages(self):
  with self.assertRaises(ValueError): fit_curve([(0,1e-9),(0,8e-10),(1,7e-10),(2,5e-10)])
if __name__=="__main__": unittest.main()
