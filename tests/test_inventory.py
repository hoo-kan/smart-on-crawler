"""
inventory 모듈 단위 테스트.

샘플 데이터(sample_data/*.csv)만으로 핵심 판정 로직을 검증한다.
selenium·webdriver 없이 pandas만으로 실행된다.
"""
import os
import sys
import unittest

import pandas as pd

# 저장소 루트를 import 경로에 추가 (실행 위치와 무관하게 inventory 모듈 import)
ROOT = os.path.join(os.path.dirname(__file__), '..')
sys.path.insert(0, ROOT)

from inventory import find_stockout_risks, find_price_diffs

SAMPLE_DIR = os.path.join(ROOT, 'sample_data')


def _load(name):
    return pd.read_csv(os.path.join(SAMPLE_DIR, name))


class StockoutRiskTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ss = _load('ss_prod_info_sample.csv')
        cls.on = _load('on_prod_info_sample.csv')

    def test_expected_risk_count(self):
        # 샘플 데이터 기준 품절 위험 상품은 16건 (Mock 모드 출력과 일치)
        risk = find_stockout_risks(self.ss, self.on)
        self.assertEqual(len(risk), 16)

    def test_risk_codes_are_supplier_soldout(self):
        risk = find_stockout_risks(self.ss, self.on)
        sold_codes = set(self.on[self.on['state'] == 'sold']['code'])
        for code in risk['sellerManagementCode']:
            self.assertIn(code, sold_codes)

    def test_risk_is_subset_of_my_store(self):
        risk = find_stockout_risks(self.ss, self.on)
        store_codes = set(self.ss['sellerManagementCode'])
        self.assertTrue(set(risk['sellerManagementCode']).issubset(store_codes))

    def test_no_risk_when_supplier_all_selling(self):
        # 공급사가 전량 판매중이면 품절 위험은 0건이어야 한다
        on_all_sell = self.on.copy()
        on_all_sell['state'] = 'sell'
        risk = find_stockout_risks(self.ss, on_all_sell)
        self.assertEqual(len(risk), 0)


class PriceDiffTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ss = _load('ss_prod_info_sample.csv')
        cls.on = _load('on_prod_info_sample.csv')

    def test_price_diff_detected(self):
        diffs = find_price_diffs(self.ss, self.on)
        self.assertGreaterEqual(len(diffs), 1)
        self.assertIn('price_diff', diffs.columns)
        # price_diff == 0 인 행은 결과에 포함되지 않는다
        self.assertTrue((diffs['price_diff'] != 0).all())

    def test_no_match_returns_empty(self):
        empty_supplier = self.on.iloc[0:0]
        diffs = find_price_diffs(self.ss, empty_supplier)
        self.assertEqual(len(diffs), 0)


if __name__ == '__main__':
    unittest.main()
