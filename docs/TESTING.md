# Manual testing

Open PowerShell in the project directory and follow the [installation instructions](../README.md#install-and-run).

## 1. Count disks in the touching synthetic example

```powershell
$python = '.\.venv\Scripts\python.exe'
& $python -c "import sys, cv2; print(sys.executable); print(cv2.__version__)"
$run = (New-Item -ItemType Directory (Join-Path ([System.IO.Path]::GetTempPath()) ("coin-demo-" + [guid]::NewGuid()))).FullName
$marked = Join-Path $run 'coin-result.png'
& $python coin_detect.py .\examples\synthetic-touching.png --output $marked
Test-Path $marked
Invoke-Item $marked
```

The import check prints the project interpreter path and OpenCV version. If `cv2` is missing, run the installation step with the same interpreter. Expect `Coins detected: 4 (hough)`, a line with the annotated image path, and `True` from `Test-Path`. Look for outlines and labels 1 through 4.

## 2. Compare both methods on the synthetic fixtures

```powershell
& $python coin_detect.py .\examples\synthetic-isolated.png --method contour
& $python coin_detect.py .\examples\synthetic-isolated.png --method hough
& $python coin_detect.py .\examples\synthetic-touching.png --method contour
```

The commands reported `5 (contour)`, `5 (hough)`, and `0 (contour)` detections with OpenCV 4.13.0. The detector found four touching disks with Hough in step 1. To regenerate both PNGs from their original circle coordinates, run `& $python -m src.synthetic_samples`.

These are controlled synthetic cases. To inspect a real photograph locally, pass its filename and compare the overlay with a manual count.

## 3. Check failure handling

```powershell
& $python coin_detect.py (Join-Path $run 'missing.jpg')
$LASTEXITCODE
& $python coin_detect.py .\examples\synthetic-touching.png --min-radius 40 --max-radius 10
$LASTEXITCODE
& $python coin_detect.py .\examples\synthetic-touching.png --output $marked
$LASTEXITCODE
```

Expect exit code `1` for each command. The messages should identify the missing file, invalid radius range, and existing output file. The synthetic input and first annotation should still open.

## 4. Run the automated suite

```powershell
& $python -m unittest discover -s tests -v
```

Expect eight tests and a final `OK`. The suite covers synthetic counts and circle positions, contour filtering, annotation, blank and corrupt images, invalid radii, and saving to a Unicode path.

## 5. Step through the Jupyter notebook

```powershell
& $python -m pip install jupyterlab matplotlib
& $python -m jupyterlab .\notebooks\coin_detection_walkthrough.ipynb
```

1. Choose the Python kernel from the environment used to install OpenCV. Select **Run > Run All Cells**.
2. Inspect the isolated and touching inputs and the grayscale view of the touching scene. The Gaussian blur should soften the disk edges.
3. Inspect the Canny output and raw contour overlay. OpenCV 4.13.0 found five raw external contours and zero accepted contour detections on the touching scene. Edge fragments contribute to the raw count.
4. Confirm the final comparison shows five contour and five Hough detections for the isolated input, then zero contour and four Hough detections for the touching input.

## Portfolio screenshots

1. Capture the final synthetic comparison with all six panel titles visible. Save it as `coin-detection-comparison.png`.
2. Capture the synthetic edge traces and contour overlay. Save it as `coin-detection-canny.png`.
3. For a CLI screenshot, place the terminal beside the annotated synthetic PNG. Include the count and crop personal paths.

Use Win+Shift+S and store captures under `D:/DeveloperPortfolio/portfolio-screenshots/coin/`. Notebook figures and CLI counts were generated during verification. Opening the notebook in Jupyter and capturing screenshots are manual steps.
