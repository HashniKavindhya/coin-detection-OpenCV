"""Count round coins in a photo and optionally save an annotated copy."""

import argparse
from math import pi
from pathlib import Path

import cv2
import numpy as np


SAMPLE = Path(__file__).resolve().parents[1] / "examples" / "synthetic-touching.png"


def read_image(path):
    data = path.read_bytes()
    image = cv2.imdecode(np.frombuffer(data, dtype=np.uint8), cv2.IMREAD_COLOR) if data else None
    if image is None:
        raise ValueError(f"Cannot decode image: {path}")
    return image


def detect_coins(image, method="hough", min_radius=None, max_radius=None):
    short_side = min(image.shape[:2])
    minimum = max(4, round(short_side * 0.04)) if min_radius is None else min_radius
    maximum = max(minimum, round(short_side * 0.25)) if max_radius is None else max_radius
    if not 1 <= minimum <= maximum <= short_side // 2:
        raise ValueError("Use radii between 1 pixel and half the shorter image dimension.")
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (11, 11), 0)
    if method == "hough":
        found = cv2.HoughCircles(
            blurred, cv2.HOUGH_GRADIENT, dp=1, minDist=2 * minimum,
            param1=150, param2=26, minRadius=minimum, maxRadius=maximum,
        )
        circles = [] if found is None else [
            tuple(map(int, circle)) for circle in np.rint(found[0])
        ]
    elif method == "contour":
        circles = contour_circles(blurred, minimum, maximum)
    else:
        raise ValueError(f"Unknown detection method: {method}")
    return sorted(circles, key=lambda circle: (circle[1], circle[0]))


def contour_circles(blurred, minimum, maximum):
    edges = cv2.Canny(blurred, 30, 150)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    circles = []
    for contour in contours:
        (x, y), radius = cv2.minEnclosingCircle(contour)
        if minimum <= radius <= maximum and cv2.contourArea(contour) >= 0.75 * pi * radius**2:
            circles.append((round(x), round(y), round(radius)))
    return circles


def annotate(image, circles):
    marked = image.copy()
    mint = (155, 235, 72)
    dark = (27, 34, 28)
    for index, (x, y, radius) in enumerate(circles, start=1):
        cv2.circle(marked, (x, y), radius, dark, 4, cv2.LINE_AA)
        cv2.circle(marked, (x, y), radius, mint, 2, cv2.LINE_AA)
        label = str(index)
        (width, height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.48, 1)
        origin = (x - width // 2, y + height // 2)
        cv2.putText(marked, label, origin, cv2.FONT_HERSHEY_SIMPLEX, 0.48, dark, 4, cv2.LINE_AA)
        cv2.putText(marked, label, origin, cv2.FONT_HERSHEY_SIMPLEX, 0.48, mint, 1, cv2.LINE_AA)
    return marked


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", nargs="?", type=Path, default=SAMPLE)
    parser.add_argument("--method", choices=["hough", "contour"], default="hough")
    parser.add_argument("--min-radius", type=int, help="Minimum coin radius in pixels.")
    parser.add_argument("--max-radius", type=int, help="Maximum coin radius in pixels.")
    parser.add_argument("--output", type=Path, help="Save annotated image to a new PNG or JPEG file.")
    args = parser.parse_args(argv)
    try:
        image = read_image(args.image)
        circles = detect_coins(image, args.method, args.min_radius, args.max_radius)
        if args.output is not None:
            extension = args.output.suffix.lower()
            if extension not in {".png", ".jpg", ".jpeg"}:
                raise ValueError("--output must end in .png, .jpg, or .jpeg.")
            success, encoded = cv2.imencode(extension, annotate(image, circles))
            if not success:
                raise ValueError("Could not encode the annotated image.")
            with args.output.open("xb") as output:
                output.write(encoded.tobytes())
    except (OSError, ValueError, cv2.error) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"Coins detected: {len(circles)} ({args.method})")
    if args.output is not None:
        print(f"Annotated image: {args.output}")


if __name__ == "__main__":
    main()
