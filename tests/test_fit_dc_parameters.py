import unittest
from scripts.fit_dc_parameters import predict, fit

class FitTests(unittest.TestCase):
    def test_cutoff(self):
        self.assertEqual(predict(2.0, 5.0, 1.0, 3.0, 0.02), 0.0)

    def test_fit_recovers_approximate_parameters(self):
        rows = []
        for vg in (3.5, 4.0, 4.5, 5.0, 5.5, 6.0):
            rows.append({"type":"transfer","vgs":vg,"vds":10.0,
                         "id":predict(vg,10.0,0.8,3.0,0.015)})
        for vd in (0.5, 1.0, 2.0, 4.0, 6.0, 8.0):
            rows.append({"type":"output","vgs":6.0,"vds":vd,
                         "id":predict(6.0,vd,0.8,3.0,0.015)})
        params, loss = fit(rows)
        self.assertLess(loss, 1e-6)
        self.assertAlmostEqual(params[1], 3.0, delta=0.15)
        self.assertAlmostEqual(params[0], 0.8, delta=0.15)

if __name__ == "__main__":
    unittest.main()
