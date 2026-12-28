import unittest
from scripts.generate_temperature_corners import render, validate_corners

PARAMS={"VTO":3.0,"KP":8.0,"RD":0.015,"RS":0.002,"RG":2.0,
"CGS":2e-9,"CGDMAX":1e-9,"CGDMIN":50e-12,"A":0.5,"IS":1e-8,
"N":1.6,"CJO":2e-9,"M":0.5,"VJ":0.7,"BV":65.0,"IBV":1e-5,
"TT":50e-9,"TNOM":27.0}

def config():
    return {"schema_version":"1.0","corners":[
      {"corner_name":"T25","temperature_c":25,"model_name":"INCFAB_T25",
       "parameters":dict(PARAMS),"provenance":{"device_id":"SYNTHETIC-001","data_status":"synthetic","source":"unit test"},
       "approval":"engineering_reviewed"},
      {"corner_name":"T125","temperature_c":125,"model_name":"INCFAB_T125",
       "parameters":{**PARAMS,"VTO":2.8,"KP":5.5,"TNOM":125},
       "provenance":{"device_id":"SYNTHETIC-001","data_status":"synthetic","source":"unit test"},
       "approval":"engineering_reviewed"}]}

class TemperatureCornerTests(unittest.TestCase):
    def test_renders_independently_selectable_sections(self):
        output=render(config())
        self.assertIn(".lib T25",output)
        self.assertIn(".lib T125",output)
        self.assertIn(".model INCFAB_T125 VDMOS",output)
        self.assertIn(".endl T125",output)

    def test_requires_two_corners(self):
        data=config(); data["corners"]=data["corners"][:1]
        with self.assertRaises(ValueError): validate_corners(data)

    def test_rejects_duplicate_temperature(self):
        data=config(); data["corners"][1]["temperature_c"]=25
        with self.assertRaises(ValueError): validate_corners(data)

    def test_rejects_unreviewed_corner(self):
        data=config(); data["corners"][0]["approval"]="pending"
        with self.assertRaises(ValueError): render(data)

if __name__=="__main__": unittest.main()
