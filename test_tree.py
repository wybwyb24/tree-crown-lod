from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from tree import export, srgb8


class TreeTests(unittest.TestCase):
    def test_mesh_levels(self):
        with TemporaryDirectory() as tmp:
            for species in ("pine", "broadleaf"):
                previous = float("inf")
                for lod in range(-1, 4):
                    path = Path(tmp) / f"{species}_{lod}.ply"
                    n, count = export(path, species, lod, 1113, 12)
                    header, data = path.read_text().split("end_header\n")
                    self.assertIn(f"element vertex {n}\n", header)
                    self.assertIn(f"element face {count}\n", header)
                    lines = data.splitlines()
                    vertices = np.loadtxt(lines[:n])
                    faces = np.loadtxt(lines[n:], dtype=int)
                    self.assertEqual(vertices.shape, (n, 6))
                    self.assertEqual(faces.shape, (count, 4))
                    self.assertTrue(np.isfinite(vertices).all())
                    self.assertAlmostEqual(vertices[:, 2].max(), 12)
                    self.assertLess(vertices[:, 2].min(), 0)
                    self.assertTrue(np.all((0 <= vertices[:, 3:]) & (vertices[:, 3:] <= 255)))
                    self.assertTrue(np.all(faces[:, 0] == 3))
                    self.assertTrue(np.all((0 <= faces[:, 1:]) & (faces[:, 1:] < n)))
                    self.assertLess(count, previous)
                    previous = count

    def test_repeatability_and_protection(self):
        np.testing.assert_array_equal(srgb8(np.array([0., 0.18, 1.])), [0, 118, 255])
        with TemporaryDirectory() as tmp:
            a, b = Path(tmp) / "a.ply", Path(tmp) / "b.ply"
            for path in (a, b):
                export(path, "pine", 1, 42, 5)
            with self.assertRaises(FileExistsError):
                export(a, "pine", 0, 7, 3)
            self.assertEqual(a.read_bytes(), b.read_bytes())
            with self.assertRaises(ValueError):
                export(Path(tmp) / "bad.ply", "pine", 1, 42, float("nan"))


if __name__ == "__main__":
    unittest.main()
