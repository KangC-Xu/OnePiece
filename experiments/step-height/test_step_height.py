import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
from step_height import measure, make_cloud, REFERENCE_UM, write_pcd


class HeightTests(unittest.TestCase):
    def test_perfect_and_reversed(self):
        xyz = make_cloud(noise_um=0, outliers=0)
        np.testing.assert_allclose(measure(xyz[::-1]), REFERENCE_UM[1:], atol=1e-7)

    def test_noise_tilt_and_missing_points(self):
        for seed in (7, 17, 32):
            xyz = make_cloud(seed, 1.2, 0.02, slope=(-0.008, 0.011))
            xyz[::11, 2] = np.nan
            np.testing.assert_allclose(measure(xyz), REFERENCE_UM[1:], atol=0.25, rtol=0)

    def test_reject_degenerate_reference(self):
        xyz = make_cloud()
        xyz[:, 1] = 0
        with self.assertRaises(ValueError):
            measure(xyz)

    def test_reject_missing_step(self):
        xyz = make_cloud()
        with self.assertRaises(ValueError):
            measure(xyz[xyz[:, 0] < 8])

    def test_binary_round_trip(self):
        with TemporaryDirectory() as folder:
            p = Path(folder) / "steps.pcd"
            xyz = make_cloud()
            write_pcd(p, xyz)
            head, data = p.read_bytes().split(b"DATA binary\n", 1)
            self.assertIn(b"POINTS 192921\n", head)
            cloud = np.frombuffer(data, dtype="<f4").reshape(-1, 3)
            np.testing.assert_allclose(measure(cloud), measure(xyz), atol=0.0001)
            with self.assertRaises(FileExistsError):
                write_pcd(p, xyz)
