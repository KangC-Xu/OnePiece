import unittest
import numpy as np
from circle import render, fit_circle, calibrate


class CircleTests(unittest.TestCase):
    def test_centers(self):
        for center in [(151.25, 115.8), (171.6, 139.03), (89.45, 86.76)]:
            for seed in range(4):
                result, radius = fit_circle(render(center, seed=seed))
                self.assertLess(np.linalg.norm(result - center), 0.08)
                self.assertLess(abs(radius - 58.6), 0.15)

    def test_reject_blank_clipping_and_square(self):
        blank = np.zeros((240, 320), dtype=np.uint8)
        square = blank.copy()
        square[50:150, 40:140] = 225
        for image in [blank, render(center=(2, 17)), square]:
            with self.assertRaises(ValueError):
                fit_circle(image)

    def test_calibration(self):
        transform = calibrate([[0, 0], [10, 0], [0, 10]], [[0, 0], [1, 0], [0, -1]])
        np.testing.assert_allclose(np.array([5, 4, 1]) @ transform, [0.5, -0.4])

    def test_reject_bad_pairs(self):
        for pairs in ([[0, 0], [1, 1], [2, 2]], [[np.nan, 0], [1, 1], [0, 2]], [[0, 1]]):
            with self.assertRaises(ValueError):
                calibrate(pairs, [[0, 0], [0, 1], [1, 0]])
