import tempfile
import unittest
from pathlib import Path
from scripts.validate_model_scorecard import read_observations, score

class ModelScorecardTests(unittest.TestCase):
    def load(self,text):
        tmp=tempfile.NamedTemporaryFile("w",newline="",encoding="utf-8",delete=False)
        tmp.write(text); tmp.close()
        self.addCleanup(Path(tmp.name).unlink)
        return read_observations(Path(tmp.name))

    def test_error_metrics_and_threshold(self):
        groups=self.load("metric,condition_id,measured,simulated,unit\n"
                         "rds_on,C1,1.0,1.1,mOhm\n"
                         "rds_on,C2,2.0,2.1,mOhm\n")
        result=score(groups,10)
        item=result["metrics"]["rds_on"]
        self.assertAlmostEqual(item["mae"],0.1)
        self.assertAlmostEqual(item["rmse"],0.1)
        self.assertEqual(item["threshold_status"],"PASS")
        self.assertEqual(result["status"],"NUMERIC_THRESHOLD_PASS_REQUIRES_ENGINEERING_REVIEW")

    def test_zero_span_is_undefined(self):
        groups=self.load("metric,condition_id,measured,simulated,unit\n"
                         "leakage,A,0,0.1,uA\n"
                         "leakage,B,0,0.2,uA\n")
        self.assertIsNone(score(groups,5)["metrics"]["leakage"]["nrmse_percent_of_measured_span"])

    def test_rejects_duplicate_pairs(self):
        with self.assertRaises(ValueError):
            self.load("metric,condition_id,measured,simulated,unit\n"
                      "gain,A,1,1,V\ngain,A,2,2,V\n")

    def test_rejects_mixed_units(self):
        groups=self.load("metric,condition_id,measured,simulated,unit\n"
                         "gain,A,1,1,V\ngain,B,2,2,mV\n")
        with self.assertRaises(ValueError):
            score(groups)

if __name__=="__main__": unittest.main()
