# Audit data guide

Run verify.py without Python optimization. All CSV files are in data/. The Word and PDF editions, scripts, reference chart, local protocol and data are covered by SHA256SUMS. The protocol's own digest is retained separately. Values in table-check.csv come from the supplied edition. A typeset revision can move the text blocks used by the checker.

| File | Meaning |
|---|---|
| axes.csv | Nine independent remeasurements using West’s threshold and row definitions. The three white/black threshold pairs are 110/15, 85/30 and 135/5. Each uses all, even, then odd rows. Index 371 is omitted because of polarity switching. |
| parameters.csv and scores.csv | Original fit parameters, calls and per-block grayscale errors. Use the selected flag within a model and clipping state. Rotations use the supplied change relative to the six reference centers. |
| forecast.csv | Measured median angle and stepped prediction fit through index 950. Degrees clockwise. |
| background.csv and association.csv | Recalculated two-frame translations in pixels, then the original 27 combinations of estimator, width and tolerance. |
| benchmark.csv | Earlier symmetric ellipse model, held fixed for the 13-pixel comparison. |
| clock.csv, windows.csv and sensitivity.csv | Selected columns of West’s model exports. Along-track components in knots. Full-window airspeed averages and replay variants. One-based labels. |
| recovery.csv and memory.csv | Simulated impulse recovery ratios and temporal optical-model results by block. |
| extra.csv and extra-parameters.csv | New clipped optimization runs. Each fit’s call count repeats on every scored row. Count the parameter rows once. |
| calls.csv and fit-*.csv | Original fit identifiers encode extended, clipping and seed. Per-call files have no header. Parameter and image hashes occupy columns 1 and 2. |
| controllers.csv | Headerless. Pitch, elevation, azimuth offset, deadband, rate cap, response time and hash of predicted path. |
| frames.csv | Headerless. Trial, exposure, condition and 11 grayscale frame hashes. |
| images.csv | Headerless. Model, clipping, seed, center index and block image hash. |
| temporal.csv | Headerless. Model, exposure, retention, persistence and 214 image hashes. |

The hash logs use SHA-256 of C-order array bytes without shape headers. They record execution of the instrumented run. Image equality is exact byte equality. Small differences in numeric libraries may change hashes. Tests sharing a scene, fitted parameters or a video are dependent.
