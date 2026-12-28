import pathlib,sys,unittest,tempfile,csv
ROOT=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/"scripts"))
from correlate_pmos002_ngspice import compare,read_waveforms
def pts(shift=0):
 return [{"time_s":t+shift,"vds_v":v,"id_a":i,"vgs_v":g} for t,v,i,g in
 [(0,10,0,0),(1,8,1,2),(2,4,2,5),(3,1,2,8),(4,0,1,8)]]
class NgspiceCorrelationTests(unittest.TestCase):
 def test_identical_waveforms_after_alignment(self):
  r=compare({"ngspice":pts(0),"incfab":pts(0.25)},4.0)
  self.assertAlmostEqual(r["alignment"]["incfab_time_shift_s"],-0.25)
  self.assertLess(r["waveform_metrics"]["vds_v"]["rmse"],1e-10)
  self.assertLess(r["switching_energy"]["absolute_error_j"],1e-10)
 def test_reports_voltage_current_and_gate_metrics(self):
  r=compare({"ngspice":pts(),"incfab":pts()},4.0)
  self.assertEqual(set(r["waveform_metrics"]),{"vds_v","id_a","vgs_v"})
 def test_rejects_missing_crossing(self):
  p=pts()
  for x in p:x["vgs_v"]=0
  with self.assertRaises(ValueError): compare({"ngspice":p,"incfab":p},4)
 def test_requires_common_overlap(self):
  a=pts()
  b=[dict(x,time_s=x["time_s"]+20) for x in pts()]
  with self.assertRaises(ValueError): compare({"ngspice":a,"incfab":b},4)
 def test_csv_loader_rejects_missing_source(self):
  with tempfile.NamedTemporaryFile("w",newline="",delete=False) as f:
   f.write("time_s,vds_v,id_a,vgs_v\n0,1,1,0\n")
   name=f.name
  try:
   with self.assertRaises(ValueError): read_waveforms(name)
  finally:pathlib.Path(name).unlink()
if __name__=="__main__":unittest.main()
