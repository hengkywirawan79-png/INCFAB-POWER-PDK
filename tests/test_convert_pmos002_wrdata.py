import csv, tempfile, unittest, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from pathlib import Path
from convert_pmos002_wrdata import convert

class ConvertWrdataTests(unittest.TestCase):
    def test_ngspice_columns_and_current_sign(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"raw.dat"; dst=Path(d)/"out.csv"
            src.write_text("time v(dmon) i(vdsense) v(g) i(vdrv)\n0 12 -0.1 0 0\n1e-9 11 -0.2 4 0.1\n2e-9 10 -0.3 5 0.2\n")
            self.assertEqual(convert(src,dst),3)
            rows=list(csv.DictReader(dst.open()))
            self.assertAlmostEqual(float(rows[1]["id_a"]),-0.2)
            self.assertEqual(rows[1]["data_source"],"ngspice")
            self.assertAlmostEqual(float(rows[1]["vgs_v"]),4)

    def test_incfab_keeps_current_sign(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"raw.dat"; dst=Path(d)/"out.csv"
            src.write_text("time v(dmon) i(vdsense) v(g) i(vdrv)\n0 12 0.1 0 0\n1 11 0.2 4 0\n2 10 0.3 5 0\n")
            convert(src,dst,"incfab")
            rows=list(csv.DictReader(dst.open()))
            self.assertAlmostEqual(float(rows[1]["id_a"]),0.2)

    def test_rejects_nonmonotonic_time(self):
        with tempfile.TemporaryDirectory() as d:
            src=Path(d)/"raw.dat"; dst=Path(d)/"out.csv"
            src.write_text("time v(dmon) i(vdsense) v(g) i(vdrv)\n0 12 0 0 0\n2 11 0 4 0\n1 10 0 5 0\n")
            with self.assertRaises(ValueError): convert(src,dst)

if __name__=="__main__": unittest.main()
