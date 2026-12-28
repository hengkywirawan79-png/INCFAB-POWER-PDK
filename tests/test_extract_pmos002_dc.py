import csv, json, math, os, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
from extract_pmos002_dc import load_measurements, extract
from model_pmos002 import DEFAULTS, drain_current

class ExtractionTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.csv=Path(self.tmp.name)/"dc.csv"
        self.truth={"vth_ref_v":2.8,"beta_ref_a_per_v2":1.8,"r_drift_ohm":0.015}
        p=DEFAULTS.copy(); p.update(self.truth)
        points=[(3.5,1.0,25),(4.0,2.0,25),(5.0,5.0,25),(6.0,8.0,25),(4.5,3.0,25)]
        with self.csv.open("w",newline="") as f:
            w=csv.writer(f); w.writerow(["vgs_v","vds_v","temp_c","id_measured_a"])
            for vg,vd,t in points: w.writerow([vg,vd,t,drain_current(vg,vd,t,p)])
    def tearDown(self): self.tmp.cleanup()
    def config(self):
        return {"parameter_grid":{"vth_ref_v":[2.7,2.8,2.9],
          "beta_ref_a_per_v2":[1.7,1.8,1.9],"r_drift_ohm":[0.01,0.015,0.02]}}
    def test_recovers_grid_truth(self):
        result=extract(load_measurements(self.csv),self.config())
        self.assertEqual(result["fitted_parameters"],self.truth)
        self.assertLess(result["fit_metrics"]["rmse_a"],1e-9)
    def test_profile_report(self):
        result=extract(load_measurements(self.csv),self.config())
        self.assertIn("profile_grid_sensitivity",result)
        self.assertIn("interpretation",result)
    def test_rejects_missing_columns(self):
        p=Path(self.tmp.name)/"bad.csv"; p.write_text("vgs_v,vds_v\n1,2\n")
        with self.assertRaises(ValueError): load_measurements(p)
    def test_rejects_too_few_rows(self):
        p=Path(self.tmp.name)/"few.csv"; p.write_text("vgs_v,vds_v,temp_c,id_measured_a\n4,2,25,1\n")
        with self.assertRaises(ValueError): load_measurements(p)
    def test_rejects_unknown_parameter(self):
        cfg={"parameter_grid":{"unknown":[1]}}
        with self.assertRaises(ValueError): extract(load_measurements(self.csv),cfg)
    def test_grid_limit(self):
        cfg={"parameter_grid":{"vth_ref_v":[2.5]*300,"beta_ref_a_per_v2":[1.0]*200}}
        with self.assertRaises(ValueError): extract(load_measurements(self.csv),cfg)

if __name__=="__main__": unittest.main()
