import unittest

import numpy as np
import pandas as pd

from src.analysis import daily_returns, price_summary, volatility_comparison


class AnalysisTests(unittest.TestCase):
    def test_returns_and_compounding(self):
        prices = pd.Series([100.0, 110.0, 99.0], index=pd.date_range('2025-01-01', periods=3))
        np.testing.assert_allclose(daily_returns(prices), [0.1, -0.1], atol=1e-12)
        summary = price_summary(prices)
        self.assertAlmostEqual(summary['period_return'], -0.01)
        self.assertEqual(summary['latest_close'], 99.0)

    def test_six_month_calendar_boundary(self):
        prices = pd.Series([10.0, 20.0, 30.0, 40.0], index=pd.to_datetime([
            '2025-01-01', '2025-05-01', '2025-05-02', '2025-11-01']))
        result = price_summary(prices)
        self.assertEqual(result['start_date'], '2025-05-01')
        self.assertAlmostEqual(result['period_return'], 1.0)

    def test_comparison_uses_sample_standard_deviation(self):
        index = pd.date_range('2025-01-01', periods=3)
        prices = pd.DataFrame({'LOW': [100, 100, 100], 'HIGH': [100, 110, 99]}, index=index)
        returns, stats = volatility_comparison(prices)
        self.assertEqual(stats.index.tolist(), ['HIGH', 'LOW'])
        self.assertAlmostEqual(stats.loc['HIGH', 'daily_std'], 0.1414213562373095)
        self.assertAlmostEqual(stats.loc['HIGH', 'cumulative_return'], -0.01)
        self.assertEqual(returns.shape, (2, 2))

    def test_bad_prices_are_rejected(self):
        index = pd.date_range('2025-01-01', periods=3)
        for values in ([100, np.nan, 110], [100, 0, 110], [100, np.inf, 110], [100, -1, 110]):
            with self.subTest(values=values), self.assertRaises(ValueError):
                daily_returns(pd.Series(values, index=index))
        for dates in (['2025-01-02', '2025-01-01'], ['2025-01-01', '2025-01-01']):
            with self.subTest(dates=dates), self.assertRaises(ValueError):
                daily_returns(pd.Series([100, 110], index=pd.to_datetime(dates)))
        with self.assertRaises(ValueError):
            daily_returns(pd.Series([100.0], index=pd.to_datetime(['2025-01-01'])))


if __name__ == '__main__':
    unittest.main()
