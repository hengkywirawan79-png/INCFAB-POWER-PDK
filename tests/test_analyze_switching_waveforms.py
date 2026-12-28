import tempfile
import unittest
from pathlib import Path
from scripts.analyze_switching_waveforms import analyze, read_waveforms

class SwitchingWaveformTests(unittest.TestCase):
    def test_energy_and_slew_metrics(self):
        groups={"on":[
            {"event_type":"turn_on","time_s":0.0,"vds_v":10.0,"id_a":0.0,"vgs_v":0.0},
            {"event_type":"turn_on","time_s":1e-6,"vds_v":5.0,"id_a":2.0,"vgs_v":5.0},
            {"event_type":"turn_on","time_s":2e-6,"vds_v":0.0,"id_a":4.0,"vgs_v":10.0}]}
        r=analyze(groups)["events"][0]
        self.assertAlmostEqual(r["signed_energy_j"],10e-6)
        self.assertAlmostEqual(r["max_abs_dvdt_v_per_s"],5e6)
        self.assertAlmostEqual(r["max_abs_didt_a_per_s"],2e6)

    def test_csv_reader(self):
        content="event_id,event_type,time_s,vds_v,id_a,vgs_v\ne1,turn_off,0,10,1,5\ne1,turn_off,1e-6,8,2,4\ne1,turn_off,2e-6,4,3,2\n"
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"wave.csv"; p.write_text(content)
            self.assertEqual(len(read_waveforms(p)["e1"]),3)

    def test_rejects_duplicate_times(self):
        rows=[{"event_type":"turn_on","time_s":t,"vds_v":1,"id_a":1,"vgs_v":1} for t in (0,1,1)]
        with self.assertRaises(ValueError): analyze({"x":rows})

if __name__=="__main__": unittest.main()
