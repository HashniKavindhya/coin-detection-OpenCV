"""Generate the two original benchmark images from drawn circles."""

from pathlib import Path

import cv2
import numpy as np


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
ISOLATED = (
    (102, 86, 38), (243, 101, 32), (361, 98, 43), (158, 221, 44), (319, 226, 36),
)
TOUCHING = ((134, 124, 38), (209, 124, 37), (276, 124, 32), (209, 195, 34))
SCENES = {"synthetic-isolated.png": ISOLATED, "synthetic-touching.png": TOUCHING}


def render_sample(circles):
    """Draw filled, antialiased disks on a simple 480 × 320 gradient."""
    row = np.linspace(235, 253, 480, dtype=np.uint8)
    gray = np.tile(row, (320, 1))
    image = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
    for x, y, radius in circles:
        cv2.circle(image, (x, y), radius, (39, 39, 39), cv2.FILLED, cv2.LINE_AA)
    return image


def main():
    EXAMPLES.mkdir(exist_ok=True)
    for name, circles in SCENES.items():
        success, encoded = cv2.imencode(".png", render_sample(circles))
        if not success:
            raise RuntimeError(f"Could not encode {name}")
        (EXAMPLES / name).write_bytes(encoded.tobytes())


if __name__ == "__main__":
    main()
