# Coin Detection using OpenCV

Count coins in a local image and export an annotated copy with a numbered circle for each detection. Two original OpenCV fixtures demonstrate how the detector handles isolated and touching disks.

## Architecture

```text
Image file -> OpenCV decoder -> grayscale and Gaussian blur
           -> Hough circles or filtered Canny contours
           -> count and optional annotated PNG/JPEG
```

The default Hough detector estimates centers and radii from circular edge segments. The contour mode preserves the original Canny approach and filters external contours by radius and by how much of their enclosing circle they fill. It works best with isolated coins.

The project uses Python, OpenCV, NumPy, and the standard-library unittest runner. The headless OpenCV package lets the CLI run without a display server.

## Install and run

From this directory in PowerShell, set `$python` to the coin project's interpreter in each new terminal. If the environment is already set up, start with the import check below. For a fresh setup with Python 3.12, create the environment and install its requirements.

```powershell
if (-not (Test-Path '.\.venv\Scripts\python.exe')) {
    py -3.12 -m venv .venv
}
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -r requirements.txt
```

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -c "import sys, cv2; print(sys.executable); print(cv2.__version__)"
& $python coin_detect.py .\examples\synthetic-touching.png --output .\coin-result.png
& $python coin_detect.py .\examples\synthetic-isolated.png --method contour
& $python -m unittest discover -s tests -v
```

If the import check reports `No module named 'cv2'`, run `& $python -m pip install -r requirements.txt` with that same interpreter. The dependency is distributed as `opencv-python-headless` and imports as `cv2`.

The touching example prints `Coins detected: 4 (hough)`. With no image argument, the command uses that synthetic fixture. To process your own photo, pass its path. PNG and JPEG output paths must point to a new file. Run `& $python coin_detect.py --help` for options, including pixel-radius bounds and `--method contour`.

## Data and limits

The [fixture generator](src/synthetic_samples.py) draws both images in code using OpenCV. The ground truth comes from the explicit centers and radii passed to `cv2.circle`. The notebook figures below are rendered from these fixtures.

| Synthetic input | Disks drawn | Contour detections | Hough detections |
| --- | ---: | ---: | ---: |
| [Isolated disks](examples/synthetic-isolated.png) | 5 | 5 | 5 |
| [Touching disks](examples/synthetic-touching.png) | 4 | 0 | 4 |

These counts were measured with OpenCV 4.13.0. The touching outlines produce merged contours and edge fragments that fail the shape or radius filter. Hough detects circles from partial arcs. This controlled test measures behavior on synthetic disks. Real photographs can introduce uneven lighting, perspective, occlusion, and circular background clutter.

The [educational notebook](notebooks/coin_detection_walkthrough.ipynb) includes executed side-by-side image outputs, from the input and grayscale conversion through Canny, raw contours, and the final Hough overlay. See [manual tests and screenshot instructions](docs/TESTING.md) to rerun it and reproduce the comparison.

Original project by Hashni Kavindhya.

## Layout and verification

- src/coin_detect.py implements image loading, detection, annotation and export.
- coin_detect.py preserves the terminal entry point.
- notebooks/ holds the executed walkthrough.
- examples/ holds the two original synthetic inputs.
- tests/ verifies both scenes, annotation, invalid input, and file output. Eight tests passed.

A future benchmark could label photographs with varied lighting and perspective to estimate generalization.

## Executed notebook figure

![Synthetic isolated and touching disks compared with contour and Hough detections](docs/images/synthetic-detection-comparison.png)
