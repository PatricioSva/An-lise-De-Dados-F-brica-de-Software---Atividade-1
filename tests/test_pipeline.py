import unittest
import numpy as np
from pipeline import generate, features, experiment
class PipelineTest(unittest.TestCase):
    def test_reproducible_and_valid(self):
        a,b=generate(),generate()
        self.assertEqual(a.execute('PRAGMA foreign_key_check').fetchall(),[])
        self.assertTrue(features(a).equals(features(b)))
        self.assertEqual(len(features(a)),66)
        a.close(); b.close()
    def test_temporal_split(self):
        db=generate(); result=experiment(features(db)); db.close()
        self.assertLess(result['train_terms'][1],result['test_terms'][0])
        self.assertEqual(result['test_rows'],18)
        self.assertTrue(np.isfinite(result['linear_regression']['mae']))
    def test_bad_cutoff(self):
        db=generate()
        with self.assertRaises(ValueError): experiment(features(db),100)
        db.close()
if __name__=='__main__': unittest.main()
