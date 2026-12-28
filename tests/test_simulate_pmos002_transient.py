import importlib.util, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("model_pmos002",ROOT/"scripts"/"model_pmos002.py")
model=importlib.util.module_from_spec(spec); spec.loader.exec_module(model)
import sys
sys.path.insert(0,str(ROOT/"scripts"))
from simulate_pmos002_transient import simulate, reverse_recovery_pulse

CFG={"time_step_s":1e-8,"stop_time_s":2e-6,"gate_drive_v":8.0,"gate_resistance_ohm":5.0,
"vds_initial_v":20.0,"vds_final_v":2.0,"vds_ramp_start_s":5e-7,"vds_ramp_end_s":1.5e-6,
"load_current_a":2.0,"ambient_c":25.0,"thermal_rth_c_per_w":1.0,"thermal_tau_s":1e-3}
class TransientTests(unittest.TestCase):
    def test_gate_rises_under_drive(self):
        r=simulate(CFG)
        self.assertGreater(r["points"][-1]["vgs_v"],r["points"][0]["vgs_v"])
    def test_drain_trajectory_is_prescribed(self):
        r=simulate(CFG)
        self.assertAlmostEqual(r["points"][0]["vds_v"],20)
        self.assertAlmostEqual(r["points"][-1]["vds_v"],2)
    def test_energy_nonnegative(self):
        self.assertGreaterEqual(simulate(CFG)["window_energy_j"],0)
    def test_gate_resistance_slows_gate(self):
        slow=dict(CFG,gate_resistance_ohm=20)
        self.assertLess(simulate(slow)["points"][-1]["vgs_v"],simulate(CFG)["points"][-1]["vgs_v"])
    def test_reverse_recovery_decay_and_integral(self):
        qrr=2e-6; tau=1e-7
        self.assertAlmostEqual(reverse_recovery_pulse(qrr,tau,0),qrr/tau)
        self.assertLess(reverse_recovery_pulse(qrr,tau,3*tau),reverse_recovery_pulse(qrr,tau,0))
    def test_invalid_step_rejected(self):
        with self.assertRaises(ValueError): simulate(dict(CFG,time_step_s=0))
if __name__=="__main__": unittest.main()
