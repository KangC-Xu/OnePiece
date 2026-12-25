import unittest
from compare import DATASETS, evaluate


class ModelTests(unittest.TestCase):
    def test_all_four_datasets(self):
        for name, load in DATASETS.items():
            with self.subTest(name=name):
                x, y = load(return_X_y=True)
                row = evaluate(x, y, regression=name == "diabetes")
                self.assertEqual(row["train"] + row["test"], len(y))
                if row["metric"] == "MAE":
                    self.assertLess(row["holdout"], row["baseline"])
                    self.assertGreater(row["cv"], 0)
                else:
                    self.assertLessEqual(row["holdout"], 1)
                    self.assertGreater(row["holdout"], row["baseline"])
