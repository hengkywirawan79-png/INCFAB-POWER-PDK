import sys, pathlib, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"scripts"))
from simulate_pmos002_circuit import simulate, _cfg
class CircuitSolverTests(unittest.TestCase):
 def test_inductor_current_rises_when_switch_on(self):
  r=simulate({"stop_time_s":2e-6}); self.assertGreater(r["points"][-1]["inductor_current_a"],0)
 def test_gate_turns_on_and_off(self):
  rows=simulate({"stop_time_s":7e-6})["points"]
  on=min(rows,key=lambda x:abs(x["time_s"]-2e-6)); off=min(rows,key=lambda x:abs(x["time_s"]-6e-6))
  self.assertGreater(on["vgs_v"],off["vgs_v"])
 def test_drain_voltage_is_bounded(self):
  r=simulate({"stop_time_s":8e-6}); self.assertGreaterEqual(r["peak_drain_voltage_v"],0); self.assertLessEqual(r["peak_drain_voltage_v"],124)
 def test_energy_and_temperature_are_finite(self):
  r=simulate({"stop_time_s":8e-6}); self.assertGreaterEqual(r["load_energy_j"],0)
  self.assertTrue(all(math_is_finite(x["temperature_c"]) for x in r["points"]))
 def test_recovery_charge_creates_current_pulse(self):
  r=simulate({"stop_time_s":7e-6,"diode_recovery_charge_c":1e-7})
  self.assertGreater(max(x["reverse_recovery_current_a"] for x in r["points"]),0)
 def test_invalid_configuration_rejected(self):
  with self.assertRaises(ValueError): _cfg({"time_step_s":0})
def math_is_finite(x): return x==x and abs(x)<1e100
if __name__=="__main__": unittest.main()
