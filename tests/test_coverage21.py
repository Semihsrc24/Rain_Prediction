"""RainCast 21 acceptance checks, independent of network access."""
import hashlib
import json
import unittest

import joblib
import numpy as np
import pandas as pd

from src.archive21 import validate
from src.coverage21 import BASE, DATA, MODEL, REPORT, CITY_REGION, REGIONS, ORIGINAL, ADDED
from src.weather_api import TURKEY_CITIES
from src.train_model import load_dataset


class TestRegionalCoverage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = pd.read_csv(DATA)

    def test_region_counts_and_live_catalog(self):
        self.assertEqual(len(TURKEY_CITIES), 81)
        self.assertEqual(len(REGIONS), 7)
        self.assertEqual(len(CITY_REGION), 21)
        self.assertTrue(set(CITY_REGION).issubset(TURKEY_CITIES))
        self.assertEqual(len(set(ADDED)), 14)
        self.assertTrue(set(ADDED).isdisjoint(ORIGINAL))
        self.assertTrue(all(len(set(cities)) == 3 for cities in REGIONS.values()))
        self.assertEqual(self.frame.groupby('region').city.nunique().tolist(), [3]*7)

    def test_daily_coverage_and_integrity(self):
        validate(self.frame,CITY_REGION)
        self.assertEqual(self.frame.groupby('city').size().tolist(), [2192]*21)
        self.assertEqual(len(self.frame),46032)
        self.assertEqual(self.frame.duplicated(['date','city']).sum(),0)
        self.assertEqual(self.frame.isna().sum().sum(),0)

    def test_baseline_unchanged(self):
        cols=['city','date']
        baseline=pd.read_csv(BASE).sort_values(cols).reset_index(drop=True)
        subset=self.frame[self.frame.city.isin(ORIGINAL)].sort_values(cols).reset_index(drop=True)
        pd.testing.assert_frame_equal(baseline,subset)
        self.assertNotEqual(BASE,DATA)
        self.assertNotEqual(MODEL.name,'rain_model.pkl')

    def test_reject_bad_inputs(self):
        city=ORIGINAL[0]
        one=self.frame[self.frame.city==city].copy()
        for corrupted in [
            one.iloc[:-1],pd.concat([one,one.iloc[:1]]),
            one.assign(Humidity=105),one.assign(Pressure=np.inf),one.assign(WindSpeed=np.nan),
            one.assign(region='incorrect')
        ]:
            with self.assertRaises(ValueError):
                validate(corrupted,[city])

    def test_test_set_sizes_and_model_provenance(self):
        info=json.loads(REPORT.read_text(encoding='utf-8'))
        self.assertEqual(hashlib.sha256(DATA.read_bytes()).hexdigest(), info['data_sha256'])
        self.assertEqual(hashlib.sha256(MODEL.read_bytes()).hexdigest(), info['model_sha256'])
        for tag,train in [('expanded_21',38367),('baseline_7',12789)]:
            self.assertEqual(info[tag]['validation']['n'],train)
            s=info[tag]['test_2025']
            self.assertEqual([s[k]['n'] for k in ['original_7','added_14','all_21']],[2555,5110,7665])
            self.assertEqual(len(s['cities']),21)
            self.assertTrue(all(x['n']==365 for x in s['cities'].values()))

    def test_predictions_for_all_21(self):
        bundle=joblib.load(MODEL)
        self.assertEqual(set(bundle['cities']),set(CITY_REGION))
        self.assertEqual(bundle['metrics']['total_samples'],len(self.frame))
        X,_,_=load_dataset(str(DATA))
        ix=self.frame.groupby('city').head(1).index
        self.assertEqual(X.loc[ix].shape,(21,18))
        probabilities=bundle['model'].predict_proba(X.loc[ix])
        self.assertEqual(probabilities.shape,(21,2))
        self.assertTrue(np.isfinite(probabilities).all())
        np.testing.assert_allclose(probabilities.sum(axis=1),1.0)
