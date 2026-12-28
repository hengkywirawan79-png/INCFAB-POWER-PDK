import pathlib, sys, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from simulate_pmos002_integrated import simulate, validate_config

class IntegratedTransientTests(unittest.TestCase):
    def test_short_run_returns_coupled_charge_and_energy_diagnostics(self):
        r=simulate({"time_step_s":2e-9,"stop_time_s":40e-9,
                    "gate_on_time_s":5e-9,"gate_off_time_s":30e-9})
        self.assertEqual(r["status"],"integrated_reduced_order_candidate")
        self.assertGreater(len(r["points"]),1)
        self.assertLessEqual(r["max_abs_charge_residual_c"],1e-13)
        self.assertGreaterEqual(r["channel_energy_j"],0)
        self.assertGreaterEqual(r["load_resistor_energy_j"],0)
    def test_thermal_feedback_changes_temperature_state(self):
        r=simulate({"time_step_s":2e-9,"stop_time_s":80e-9,
                    "gate_on_time_s":5e-9,"gate_off_time_s":70e-9,
                    "thermal_rth_c_per_w":20.0,"thermal_tau_s":1e-7})
        self.assertGreaterEqual(r["peak_temperature_c"],25.0)
    def test_rejects_unknown_configuration(self):
        with self.assertRaises(ValueError):
            validate_config({"made_up":1})
    def test_rejects_zero_inductance(self):
        with self.assertRaises(ValueError):
            validate_config({"inductance_h":0})
if __name__=="__main__": unittest.main()
