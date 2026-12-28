import unittest
from scripts.correlate_switching import correlate, metrics

def wave(scale=1.0):
    return [
      {"time_s":0.0,"vds_v":10.0*scale,"id_a":0.0,"vgs_v":0.0},
      {"time_s":1e-6,"vds_v":5.0*scale,"id_a":2.0*scale,"vgs_v":5.0},
      {"time_s":2e-6,"vds_v":0.0,"id_a":4.0*scale,"vgs_v":10.0}]

class SwitchingCorrelationTests(unittest.TestCase):
    def test_paired_energy_and_error(self):
        groups={("nominal","on1","turn_on","measured"):wave(),
                ("nominal","on1","turn_on","simulated"):wave(1.1)}
        r=correlate(groups)["comparisons"][0]
        self.assertAlmostEqual(r["measured"]["signed_energy_j"],10e-6)
        self.assertAlmostEqual(r["absolute_percentage_error"]["signed_energy_j"],21.0)
        self.assertAlmostEqual(r["absolute_percentage_error"]["peak_vds_v"],10.0)

    def test_requires_both_sources(self):
        with self.assertRaises(ValueError):
            correlate({("c1","e1","turn_on","measured"):wave()})

    def test_metrics_reject_nonmonotonic_input(self):
        rows=wave(); rows[2]["time_s"]=0.5e-6
        with self.assertRaises(ValueError): metrics(rows)

    def test_zero_measured_value_has_no_percentage_error(self):
        self.assertIsNone(__import__("scripts.correlate_switching",fromlist=["error_pct"]).error_pct(1,0))

if __name__=="__main__": unittest.main()
