import tempfile
import unittest
from pathlib import Path
from scripts.fit_dc_temperature import analyze, load_groups

def rows_at(temp, vto, beta, lam):
    rows=[]
    for vgs in (2.5,3.0,3.5,4.0,4.5,5.0):
        over=max(vgs-vto,0)
        current=0.5*beta*over*over*(1+lam*5.0)
        rows.append({"type":"transfer","vgs":vgs,"vds":5.0,"id":current})
    for vds in (1.0,2.0,3.0,4.0,5.0,6.0):
        over=max(4.5-vto,0)
        current=beta*(over*vds-0.5*vds*vds) if vds<over else 0.5*beta*over*over
        current*=1+lam*vds
        rows.append({"type":"output","vgs":4.5,"vds":vds,"id":max(current,0)})
    return rows

class DCTemperatureTests(unittest.TestCase):
    def test_analyze_returns_per_temperature_candidates(self):
        groups={25:rows_at(25,2.0,0.8,0.02),75:rows_at(75,1.8,0.6,0.02),125:rows_at(125,1.6,0.45,0.02)}
        result=analyze(groups)
        self.assertEqual(len(result["temperature_points"]),3)
        self.assertIn("vto_v_per_c",result["trends"])
        self.assertIn("beta_percent_per_c_relative_to_lowest_temperature",result["trends"])
        self.assertIn("NOT_VDMOS_CALIBRATION",result["status"])

    def test_csv_loader_requires_multiple_temperatures(self):
        content="measurement_type,vgs_v,vds_v,id_a,temperature_c\n"
        for row in rows_at(25,2.0,0.8,0.02):
            content+=f'{row["type"]},{row["vgs"]},{row["vds"]},{row["id"]},25\n'
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"one_temp.csv"; p.write_text(content)
            with self.assertRaises(ValueError): load_groups(p)

    def test_linear_trend(self):
        from scripts.fit_dc_temperature import linear_trend
        result=linear_trend([(25,3.0),(75,2.5),(125,2.0)])
        self.assertAlmostEqual(result["slope_per_c"],-0.01)
        self.assertAlmostEqual(result["r_squared"],1.0)

if __name__=="__main__": unittest.main()
