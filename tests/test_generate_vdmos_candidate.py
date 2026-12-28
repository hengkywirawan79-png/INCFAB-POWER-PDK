import unittest
from scripts.generate_vdmos_candidate import validate, render

BASE = {
 "schema_version":"1.0","model_name":"TEST_POWER","approval":"engineering_reviewed",
 "provenance":{"device_id":"SYNTHETIC","temperature_c":25,"data_status":"synthetic"},
 "parameters":{"VTO":3,"KP":8,"RD":0.015,"RS":0.002,"RG":2,"CGS":2e-9,
 "CGDMAX":1e-9,"CGDMIN":5e-11,"A":0.5,"IS":1e-8,"N":1.6,"CJO":2e-9,
 "M":0.5,"VJ":0.7,"BV":65,"IBV":1e-5,"TT":5e-8,"TNOM":27}
}

class CandidateGeneratorTests(unittest.TestCase):
 def test_renders_ngspice_library(self):
  text=render(BASE)
  self.assertIn(".model TEST_POWER VDMOS",text)
  self.assertIn(".endl TEST_POWER_LIB",text)
 def test_rejects_unreviewed(self):
  data=dict(BASE); data["approval"]="draft"
  with self.assertRaises(ValueError): validate(data)
 def test_rejects_capacitance_order(self):
  data={**BASE,"parameters":dict(BASE["parameters"])}
  data["parameters"]["CGDMIN"]=2e-9
  with self.assertRaises(ValueError): validate(data)
 def test_rejects_missing_provenance(self):
  data={**BASE,"provenance":{"data_status":"synthetic"}}
  with self.assertRaises(ValueError): validate(data)

if __name__=="__main__": unittest.main()
