"""Small numerical regressions for the four templates changed in PR #1."""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

templates = (
    Path(__file__).resolve().parents[1]
    / "skills/math-modeling-solver/references/code-templates/python"
)
sys.path.insert(0, str(templates / "ml"))
sys.path.insert(0, str(templates / "optimization"))

from cvar_robust_opt_template import CVaRPortfolio
from gmm_em_template import GMM
from nsga2_template import NSGA2, Individual
from time_series_forecast_template import TimeSeriesForecaster


class TemplateRegressions(unittest.TestCase):
    def test_month_end(self):
        model = TimeSeriesForecaster()
        self.assertEqual(model.freq, pd.offsets.MonthEnd())
        self.assertTrue(model._load_data().index.is_month_end.all())
        dates = pd.date_range("2024-01-01", periods=2, freq=model.freq)
        self.assertEqual(dates[-1], pd.Timestamp("2024-02-29"))

    def test_gmm_duplicate_data(self):
        x = np.ones((6, 2))
        model = GMM(n_components=3)
        model._initialize(x)
        self.assertEqual(model.means_.shape, (3, 2))
        np.testing.assert_allclose(model._e_step(x).sum(axis=1), 1.0)

    def test_cvar_matches_linear_program(self):
        returns = np.array([0.10, 0.20, -0.30, -0.40])
        model = CVaRPortfolio(n_assets=1, n_scenarios=4)
        for alpha, expected in [(0.50, 0.35), (0.375, 0.55 / 1.5)]:
            with self.subTest(alpha=alpha):
                _, _, optimized = model.optimize_cvar(returns[:, None], alpha)
                _, measured = model.compute_var_cvar(-returns, alpha)
                self.assertAlmostEqual(optimized, expected)
                self.assertAlmostEqual(measured, expected)

    def test_nondominated_sort(self):
        points = [Individual(np.zeros(2)) for _ in range(3)]
        for item, obj in zip(points, [(1, 2), (2, 1), (3, 3)]):
            item.objectives = np.array(obj)
        NSGA2()._non_dominated_sort(points)
        self.assertEqual([item.rank for item in points], [0, 0, 1])


if __name__ == "__main__":
    unittest.main()
