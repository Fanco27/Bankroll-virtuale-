"""Independent checks of paired scoring and calibration edge cases."""
import math
import unittest

from bankroll import forecast_metrics


class ForecastMetricTests(unittest.TestCase):
    def test_hand_calculated_scores_and_calibration(self):
        metrics = forecast_metrics([((.5, .25, .25), 0), ((.5, .25, .25), 1)])
        self.assertAlmostEqual(metrics['brier'], (.375 + .875) / 2)
        self.assertAlmostEqual(metrics['log_loss'], (math.log(2) + math.log(4)) / 2)
        for label, probability, observed, index in (
                ('1', .5, .5, 5), ('X', .25, .5, 2), ('2', .25, 0., 2)):
            bins = metrics['calibration'][label]
            self.assertEqual(sum(b['count'] for b in bins), 2)
            self.assertEqual(bins[index]['count'], 2)
            self.assertEqual(bins[index]['mean_probability'], probability)
            self.assertEqual(bins[index]['observed_frequency'], observed)

    def test_zero_one_and_bin_boundaries(self):
        forecasts = [((i / 10, 0., 1 - i / 10), 0) for i in range(11)]
        metrics = forecast_metrics(forecasts)
        bins = metrics['calibration']['1']
        self.assertEqual([b['count'] for b in bins], [1] * 9 + [2])
        self.assertAlmostEqual(bins[9]['mean_probability'], .95)
        self.assertTrue(math.isfinite(metrics['log_loss']))
        self.assertAlmostEqual(forecast_metrics([((0., 0., 1.), 0)])['log_loss'],
                               -math.log(1e-15))

    def test_empty_forecasts_have_no_scores(self):
        metrics = forecast_metrics([])
        self.assertIsNone(metrics['brier'])
        self.assertIsNone(metrics['log_loss'])
        for bins in metrics['calibration'].values():
            self.assertEqual(len(bins), 10)
            for bucket in bins:
                self.assertEqual(bucket['count'], 0)
                self.assertIsNone(bucket['mean_probability'])
                self.assertIsNone(bucket['observed_frequency'])


if __name__ == '__main__':
    unittest.main()
