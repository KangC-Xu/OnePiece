# Measurement and machine learning experiments

English · [简体中文](README.zh-CN.md) · [Back to OnePiece](../README.md)

How much of a height reading comes from the part, and how much comes from the tilt of the table? These standalone Python examples use synthetic geometry and datasets bundled with scikit-learn. The Qt application and model weights are optional for the repository as a whole. None of the scripts below need them.

[![Fit a reference plane to a tilted point cloud and compare the three terrace heights](https://cdn.jsdelivr.net/gh/KangC-Xu/OnePiece@df01894/experiments/steps.svg)](steps.svg)

## Reproduce the results

Start at the repository root with Python 3.12 in an isolated environment. Use the Python executable from that environment for all five commands.

```shell
python -m pip install -r experiments/requirements.txt
python experiments/step-height/step_height.py
python experiments/vision/circle.py
python experiments/models/compare.py
python experiments/check.py
```

### 1. Remove tilt before measuring a step

[Generate the cloud](step-height/step_height.py) · [Five tests](step-height/test_step_height.py) · [Why a round trip changed the result](REVIEW.md)

The example creates 192,921 points on a 0.02 mm grid. It adds a known slope, 1 µm Gaussian noise and 1% outliers. A least-squares plane fitted on the first terrace supplies the reference. Iterative rejection removes large residuals. The median residual on each remaining terrace gives a vertical height relative to the base.

| Synthetic reference | Estimate | Signed error |
| ---: | ---: | ---: |
| 50 µm | 50.003 µm | +0.003 µm |
| 80 µm | 79.998 µm | −0.002 µm |
| 110 µm | 109.998 µm | −0.002 µm |

The script writes `steps.pcd` in the working directory if that name is free. Coordinates are little-endian float32 XYZ in millimeters. The four regions are fixed for this sample. These errors characterize a seeded simulation. Assessing an instrument would require a calibrated reference and repeated acquisitions.

### 2. From pixel edges to a position

[Circle and calibration](vision/circle.py) · [Four tests](vision/test_circle.py)

The detector first finds a bright target, then samples 360 radial profiles. Interpolation at gray level 128 refines the edge before a circle fit. On the default synthetic image the reference center is (141.35, 112.70) px. The fitted center was (141.3498, 112.6963) px, a **0.0037 px** distance on this example. Four simulated point pairs map the center to (3.41350, 3.87304) mm. The test suite also checks clipped shapes, blank images and degenerate calibration inputs.

### 3. Compare a model with a simple baseline

[Model comparison](models/compare.py) · [Checks](models/test_compare.py)

Reserve 25% of each dataset before preprocessing. Within each of five training folds, fit the scaler and tune regularization for logistic regression or ridge regression. The classification baseline always predicts the most common training class. The regression baseline predicts the training median.

| Dataset | Metric | Baseline on test | CV on training data | Held-out score |
| --- | --- | ---: | ---: | ---: |
| Iris | Macro F1 ↑ | 0.1600 | 0.9632 | 0.9230 |
| Wine | Macro F1 ↑ | 0.1905 | 0.9854 | 1.0000 |
| Breast cancer | Macro F1 ↑ | 0.3863 | 0.9745 | 0.9774 |
| Diabetes | MAE ↓ | 63.9550 | 45.5676 | 41.5073 |

Results use a single split with seed 42. The Wine test set contains only 45 rows. A perfect score on this split gives no guarantee on a new dataset. The datasets are used for teaching only.
