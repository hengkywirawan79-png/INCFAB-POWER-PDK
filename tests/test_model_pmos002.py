import importlib.util, pathlib, unittest
P=pathlib.Path(__file__).resolve().parents[1]/"scripts"/"model_pmos002.py"
spec=importlib.util.spec_from_file_location("model_pmos002",P)
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class TrenchCandidateTests(unittest.TestCase):
    def test_cutoff_and_on_state(self):
        self.assertEqual(m.drain_current(0,10),0)
        self.assertGreater(m.drain_current(8,1),0)
    def test_drain_current_monotonic_with_gate(self):
        vals=[m.drain_current(v,5) for v in (3.5,4.5,5.5,6.5)]
        self.assertEqual(vals,sorted(vals))
    def test_drift_resistance_reduces_current(self):
        base=m.drain_current(8,2)
        higher=m.drain_current(8,2,params={"r_drift_ohm":0.2})
        self.assertLess(higher,base)
    def test_capacitance_decreases_with_vds(self):
        self.assertGreater(m.capacitances(0)["cgd_f"],m.capacitances(30)["cgd_f"])
        self.assertGreater(m.capacitances(0)["ciss_f"],m.capacitances(30)["ciss_f"])
    def test_terminal_charge_conservation(self):
        q=m.terminal_charges(5,20)
        self.assertAlmostEqual(q["qg_c"]+q["qd_c"]+q["qs_c"],0.0,places=24)
    def test_nonlinear_drain_source_charge_derivative(self):
        dv=1e-4; p=m.parameters()
        q1=m._integrated_cds_charge(10+dv,p); q0=m._integrated_cds_charge(10-dv,p)
        c=m.capacitances(10)["cds_f"]
        self.assertAlmostEqual((q1-q0)/(2*dv),c,delta=c*1e-6)
    def test_output_capacitance_contains_independent_cds(self):
        c=m.capacitances(10)
        self.assertAlmostEqual(c["coss_f"],c["cgd_f"]+c["cds_f"])
        self.assertGreater(c["coss_f"],c["cgd_f"])
    def test_drain_source_charge_is_odd(self):
        p=m.parameters()
        self.assertAlmostEqual(m._integrated_cds_charge(5,p),-m._integrated_cds_charge(-5,p),places=24)
    def test_terminal_charge_matches_capacitance_derivative(self):
        dv=1e-5
        q1=m.terminal_charges(4+dv,12)["qg_c"]
        q0=m.terminal_charges(4-dv,12)["qg_c"]
        c=m.capacitances(12,vgs_v=4)["ciss_f"]
        self.assertAlmostEqual((q1-q0)/(2*dv),c,delta=c*1e-5)
    def test_gate_charge_path_starts_at_zero_and_changes(self):
        path=m.gate_charge_path([(0,20),(4,20),(6,10),(8,4)])
        self.assertEqual(path[0]["gate_charge_c"],0)
        self.assertGreater(path[-1]["gate_charge_c"],0)
    def test_cgd_charge_is_defined_when_gate_exceeds_drain(self):
        q=m.terminal_charges(10,0)
        self.assertTrue(all(abs(v)<1e-6 for v in q.values()))
    def test_diode_polarity(self):
        self.assertEqual(m.body_diode_current(-1),0)
        self.assertGreater(m.body_diode_current(0.8),0)
    def test_temperature_trend(self):
        self.assertLess(m.evaluate(4,5,125)["vth_candidate_v"],m.evaluate(4,5,25)["vth_candidate_v"])
    def test_reject_unknown_parameters(self):
        with self.assertRaises(ValueError): m.parameters({"made_up":1})
    def test_reject_absolute_zero_violation(self):
        with self.assertRaises(ValueError): m.drain_current(5,2,-300)

if __name__=="__main__": unittest.main()
