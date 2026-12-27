import unittest
from pathlib import Path
import pandas as pd
from run import comparison,sample_size
ROOT=Path(__file__).resolve().parents[1]
class ProjectTests(unittest.TestCase):
    def test_identical_rates(self):
        lift,p,ci=comparison(50,50,1000,1000,.025)
        self.assertEqual(lift,0); self.assertEqual(p,1)
        self.assertLess(ci[0],0); self.assertGreater(ci[1],0)
    def test_sample_size(self):
        self.assertGreater(sample_size(.01,.002,.025),sample_size(.01,.005,.025))
    def test_outputs(self):
        d=pd.read_csv(ROOT/"outputs/experiment_comparisons.csv")
        self.assertEqual(len(d),2)
        self.assertTrue((d.p_bonferroni>=d.p_raw).all())
        a=pd.read_csv(ROOT/"outputs/arm_metrics.csv")
        self.assertEqual(a.assigned_users.sum(),64000)
if __name__=="__main__": unittest.main()
