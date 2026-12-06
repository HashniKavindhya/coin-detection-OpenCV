from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import cv2
import numpy as np

from coin_detect import SAMPLE, annotate, detect_coins, read_image
from src.synthetic_samples import EXAMPLES, ISOLATED, TOUCHING


SCRIPT = Path(__file__).resolve().parents[1] / "coin_detect.py"


class CoinDetectionTests(unittest.TestCase):
    def assert_detected_circles(self, detected, expected):
        self.assertEqual(len(detected), len(expected))
        for x, y, radius in expected:
            self.assertTrue(
                any(abs(dx - x) <= 3 and abs(dy - y) <= 3 and abs(dr - radius) <= 3
                    for dx, dy, dr in detected),
                f"Expected a detection near {(x, y, radius)}, got {detected}",
            )

    def test_both_methods_detect_five_isolated_synthetic_coins(self):
        image = read_image(EXAMPLES / "synthetic-isolated.png")
        for method in ("hough", "contour"):
            with self.subTest(method=method):
                self.assert_detected_circles(detect_coins(image, method), ISOLATED)

    def test_hough_detects_four_touching_synthetic_coins(self):
        image = read_image(SAMPLE)
        self.assert_detected_circles(detect_coins(image), TOUCHING)
        self.assertEqual(detect_coins(image, method="contour"), [])

    def test_annotation_changes_a_copy_and_preserves_shape(self):
        image = read_image(SAMPLE)
        circles = detect_coins(image)
        marked = annotate(image, circles)
        self.assertEqual(marked.shape, image.shape)
        self.assertFalse(np.shares_memory(marked, image))
        self.assertFalse(np.array_equal(marked, image))

    def test_contours_find_three_isolated_disks_and_ignore_square(self):
        image = np.full((280, 420, 3), 245, dtype=np.uint8)
        centers = [(90, 90), (220, 95), (330, 190)]
        for center in centers:
            cv2.circle(image, center, 30, (25, 25, 25), -1)
        cv2.rectangle(image, (60, 175), (120, 235), (25, 25, 25), -1)
        circles = detect_coins(image, method="contour")
        self.assertEqual(len(circles), 3)
        for (x, y, radius), (expected_x, expected_y) in zip(circles, centers):
            self.assertLessEqual(abs(x - expected_x), 2)
            self.assertLessEqual(abs(y - expected_y), 2)
            self.assertLessEqual(abs(radius - 30), 3)

    def test_blank_image_has_no_coins(self):
        image = np.zeros((160, 240, 3), dtype=np.uint8)
        for method in ("hough", "contour"):
            with self.subTest(method=method):
                self.assertEqual(detect_coins(image, method), [])

    def test_invalid_radius_range_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Use radii"):
            detect_coins(read_image(SAMPLE), min_radius=40, max_radius=10)

    def test_corrupt_image_is_rejected(self):
        with TemporaryDirectory() as directory:
            invalid = Path(directory) / "bad.jpg"
            invalid.write_bytes(b"not an image")
            with self.assertRaisesRegex(ValueError, "Cannot decode image"):
                read_image(invalid)

    def test_cli_saves_annotation_and_preserves_existing_output(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "r\u00e9sultat.png"
            command = [sys.executable, str(SCRIPT), "--output", str(output)]
            result = subprocess.run(command, check=True, capture_output=True, text=True)
            self.assertIn(f"Coins detected: {len(TOUCHING)} (hough)", result.stdout)
            self.assertEqual(read_image(output).shape, read_image(SAMPLE).shape)
            before = output.read_bytes()
            repeated = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(repeated.returncode, 1)
            self.assertEqual(output.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
