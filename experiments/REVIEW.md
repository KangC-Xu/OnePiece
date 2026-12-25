# Reviewing an AI-assisted change

[English](REVIEW.md) · [简体中文](REVIEW.zh-CN.md)

A small example from the step-height experiment shows why the test must include file I/O.

### 1. Specify the invariant

A scan measured from memory and the same scan reloaded from binary PCD should produce the same terrace heights within **0.0001 µm** for this deterministic synthetic fixture. This is a serialization regression tolerance.

### 2. Reproduce the failure

With a 0.02 mm sampling pitch, an exclusion band of 0.12 mm puts the selection boundary exactly on a sampled column. A float32 coordinate can round to the other side of the boundary. In one local run the highest terrace moved by about 0.00053 µm.

### 3. Change the selection and replay

Moving the boundary to 6.5 sample intervals leaves half a pitch on either side. Review the region masks in [step_height.py](step-height/step_height.py), then run `python experiments/check.py` from the repository root. The [round-trip test](step-height/test_step_height.py) writes to a temporary directory and reads the binary payload back.

### Review prompt

> Identify the physical units and the coordinate conversion at each step. Propose the smallest change that keeps the selected samples stable. Include a test that fails with the old boundary and explain which claims still require a physical reference.

The prompt needs only a synthetic example. Keep original scans, machine settings and private logs out of the review.
