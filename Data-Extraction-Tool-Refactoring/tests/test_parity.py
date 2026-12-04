"""Check that the hard-coded (before) and config-driven (after) versions return the same data.

The same idea as comparing old and new environments after a migration:
after changing the structure, confirm the output is unchanged across many conditions.

    python -m unittest discover tests
"""
import itertools
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "before")]

import make_sample_data  # noqa: E402
from extract import extract  # noqa: E402
from extract_hardcoded import extract_hardcoded  # noqa: E402

MODELS = ["model_a", "model_b", "model_c"]


class ParityTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        make_sample_data.main()

    def test_same_results(self):
        cases = 0
        for service, tz, mode in itertools.product(["service_a", "service_b"], ["KST", "UTC"], ["and", "or"]):
            for k in range(1, len(MODELS) + 1):
                for models in itertools.combinations(MODELS, k):
                    new_pm, new_c = extract(service, "2026-01-05", "2026-01-20", list(models), mode, tz)
                    old_pm, old_c = extract_hardcoded(service, "2026-01-05", "2026-01-20", list(models), mode, tz)
                    self.assertEqual(new_pm.keys(), old_pm.keys())
                    for name in new_pm:
                        self.assertTrue(new_pm[name].equals(old_pm[name]), (service, tz, mode, models, name))
                    self.assertTrue(new_c.equals(old_c), (service, tz, mode, models))
                    cases += 1
        print(f"\n{cases} cases matched")

    def test_and_is_subset_of_or(self):
        models = ["model_a", "model_b"]
        _, and_c = extract("service_a", "2026-01-01", "2026-01-31", models, "and")
        _, or_c = extract("service_a", "2026-01-01", "2026-01-31", models, "or")
        self.assertTrue(set(and_c["user_id"]) <= set(or_c["user_id"]))


if __name__ == "__main__":
    unittest.main()
