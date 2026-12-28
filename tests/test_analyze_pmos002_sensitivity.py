import pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from analyze_pmos002_sensitivity import analyze

class Pmos002SensitivityTests(unittest.TestCase):
    def config(self):
        return {"operating_point":{"vgs_v":8.0,"vds_v":24.0,"temp_c":25.0},
          "sweeps":{"vth_ref_v":[2.8,3.0,3.2],"beta_ref_a_per_v2":[1.5,2.0,2.5],
                    "r_drift_ohm":[0.01,0.02,0.03]},
          "parasitics":{"stray_inductance_h":10e-9,"di_dt_a_per_s":1e8},
          "targets":{"id_a":{"value":8.0,"weight":1.0},"coss_f":{"value":1.2e-9,"weight":0.5}}}
    def test_baseline_and_rankings_present(self):
        r=analyze(self.config())
        self.assertIn("id_a",r["baseline_metrics"])
        self.assertEqual(len(r["metric_influence_rankings"]["id_a"]),3)
        self.assertEqual(r["grid_candidate_count"],27)
    def test_target_grid_selects_candidate(self):
        r=analyze(self.config())
        self.assertIsNotNone(r["best_grid_candidate"])
        self.assertEqual(r["optimization_status"],"best_candidate_by_user_targets_not_physical_optimization")
    def test_sensitivity_only_without_targets(self):
        c=self.config(); c.pop("targets")
        r=analyze(c)
        self.assertIsNone(r["best_grid_candidate"])
        self.assertEqual(r["optimization_status"],"sensitivity_only_no_targets")
    def test_peak_voltage_proxy(self):
        r=analyze(self.config())
        self.assertAlmostEqual(r["baseline_metrics"]["peak_vds_proxy_v"],25.0)
    def test_rejects_unknown_parameter(self):
        c=self.config(); c["sweeps"]["made_up"]=[1]
        with self.assertRaises(ValueError): analyze(c)
    def test_rejects_excessive_grid(self):
        c=self.config(); c["sweeps"]={"vth_ref_v":list(range(1,101)),"beta_ref_a_per_v2":list(range(1,101))}
        with self.assertRaises(ValueError): analyze(c)

if __name__=="__main__": unittest.main()
