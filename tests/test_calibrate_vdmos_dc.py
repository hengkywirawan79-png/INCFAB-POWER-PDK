import unittest
from scripts.calibrate_vdmos_dc import fit, netlist, VALUE_RE

class CalibrationTests(unittest.TestCase):
 def test_netlist_contains_operating_point(self):
  deck=netlist({"VTO":3,"KP":8,"RD":0.01,"RS":0.002},{"vgs":5,"vds":2},"TEST")
  self.assertIn("M1 D G 0 0 TEST",deck)
  self.assertIn("print -i(VDS)",deck)
 def test_current_parser(self):
  self.assertAlmostEqual(float(VALUE_RE.search("i(vds) = -1.25e-3").group(1)),-0.00125)
 def test_bounded_fit(self):
  rows=[{"vgs":x,"vds":1.0,"id":2*x} for x in (1,2,3,4)]
  initial={"VTO":1.0,"KP":2.0,"RD":0.1,"RS":0.1}
  bounds={"VTO":[0.0,2.0],"KP":[0.1,5.0],"RD":[0.0,1.0],"RS":[0.0,1.0]}
  def runner(p,r): return 2*r["vgs"]+(p["VTO"]-1)**2+(p["RD"]+p["RS"])*0.01+(p["KP"]-2)*0.01
  fitted,score=fit(rows,initial,bounds,runner,30)
  self.assertLessEqual(fitted["VTO"],2.0)
  self.assertTrue(0.0<=fitted["RD"]<=1.0)
  self.assertGreaterEqual(score,0.0)

if __name__=="__main__": unittest.main()
