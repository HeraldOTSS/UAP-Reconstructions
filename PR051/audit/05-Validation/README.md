# PR051 | Continuous pointing and pre-departure validation

The smooth model closely follows the earlier compact image, but predicts the streak too far right in all five test frames. The modeled visible center moves 515 px versus 494 measured. A similar total shift does not guarantee accurate positions. In the last compared frame the model already places about 30% of its time samples beyond the right edge. Without clipping the predicted shift is about 569 px. Direction, blur and exit cannot certify constant velocity.

## Reproduce

Run from the extracted directory with Python and the archived inputs.

    python -m pip install numpy scipy matplotlib pillow
    python evaluate.py
    python bounded.py
    python chart.py

For optional re-extraction install FFmpeg on PATH, run python extract.py before these commands, and install opencv-python-headless for python verify_inputs.py. The optional scripts download about 247 MB unless public.mp4 and west.mov already exist. They check digests. The second script is the preceding departure audit's image check for calibration, final measurements, registration and the ten original compact centers. Manual coordinates require visual review. Files include the candidate readings and HUD crops. Different decoders, solvers and libraries can change output. checks.txt records this run. No video files are in the archive.

Public video description https://realufo.org/doc/DOW-UAP-PR051 and edited clip discussion https://www.metabunk.org/threads/pr051-syria-uap-2021-apparent-instantaneous-acceleration.14733/page-2 . Exact URLs and hashes are in extract.py. These presentations share source imagery.

## What was withheld

The analysis is retrospective. The event and some earlier controls were previously examined. West indices are zero-based, one above the manual spreadsheet in this window. Registration uses a fixed median of six background transforms from West 1199–1204. The 16 held-out OBJECT positions do not set model parameters. Background registration from that interval provides a common pixel grid. The check is not a prospective blind experiment.

extract.py measures all 48 compact positions in West 1157–1204 by averaging bright pixels near the maximum of a 20 pixel box filter. Review compact.jpg in row order. The target overlaps some HUD and background features. This implementation uses floating point filtering, which shifts some old centers by a few pixels. The two anchor frames 1157 and 1188 establish the initial path. pre.py selects the second-difference penalty by mean projected error at the 30 intervening positions. Input per coordinate is sum of squared residuals at the available HUD times plus penalty times sum of squared second differences on the frame grid. The first 32 frames have no retained HUD readings after 1174, so their tail is extrapolated. The largest tested penalty wins and makes this nearly a straight trend. Extend the last pointing rate to 1204 without using later readings. validation.csv compares that forecast with a straight line through the same two image centers. The mean errors on 1189–1204 are 8.3 and 12.2 px. The last forecast error reaches 22.1 px.

## Departure reconstruction

Re-estimate the path with compact anchors 1157 and 1204 and HUD through 1204. Neither the five streak positions nor widths set these parameters. digits.csv combines the original four early pairs, twelve additional manual readings and the supplied sheet. Gaps were left where hard to read. After 1204 fit piecewise linear knot values at 1207, 1211 and 1215 to the subsequent coordinates with the starting value fixed. These times approximate the mode transition, resumption of eastward progress and last sample. Use shape-preserving cubic interpolation of the resulting grid for continuous pointing. This is offline and conditional on subsequent HUD values. prediction.csv includes tests moving individual knots by one frame, omitting new readings, varying phase or using a shorter velocity estimate. Comparing short and long smooth fits is heavily constrained by the near-linear pointing assumption.

The ground intercept is the estimated terrain intersection of the crosshair. The local east, north, up camera model assumes flat terrain, no roll, bearing 14 degrees, 22.62 NM slant and 41.55 km ground range, field width 59 m and a 4:3 view stretched to 1280 by 720. Platform velocity components are -59, -14, 0 m/s and trial acceleration is 2 m/s² south. Place the two observed rays at trial ranges set by 10 km at West 1204 and opening 25 m/s. Join the positions with constant world velocity. These are assumptions, not navigation or object range measurements.

Use 301 equally weighted samples over 73.57 ms from the earlier blur test, clip at image edges and measure visible center and 5th–95th percentile horizontal span. The previous run used 601 samples. Compare West 1206–1210 to public 8555–8559 and skip the near-repeat 8560. The main model has no visible sample at 8562, when a faint residual remains. The public and West alignment may vary. The earlier uniform blur calibration and final thresholded measurements come from calibration.csv and observed.csv.

## Checks and limitations

- The smooth pre-event fit misses individual retained HUD entries by as much as 8.3 m. bounded.py minimizes curvature while respecting ±0.5, 1.5 or 2.5 m around legible sheet entries, ±2.5 m for earlier entries and a whole units digit plus rounding for flagged entries. It fits the entire interval offline. Mean errors on 46 interior frames are 64–70 px, versus 10 px with aggressive smoothing. The bounded check also changes the fitting method. It does not isolate a single cause.
- background.csv tracks the strongest vertical brightness rise in two strips from public 8554–8559. Project two stationary flat-ground points initialized on the band, comparing the same timing shifts for both. The observed band may move across a slope or change shape. This checks only vertical behavior. A later half frame improves its mean absolute error from 7.7 to 3.8 px while target error grows from 79 to 141 px. Earlier timing does the reverse. No common offset is established.
- trials.csv and envelope.csv contain three sets of 500 seeded scenarios. Digits vary the uncertain units listed in evaluate.py uniformly from 0 to 9, earlier readings by up to 2 m and all readings by half a meter of rounding. Timing varies phase by half a frame each way and effective blur from 59.1 to 79.3 ms. Combined also varies range among 5, 10 and 20 km, platform north acceleration from -4 to 0 m/s², bearing from 13 to 15 degrees and opening from 0 to 50 m/s. Each trial uses one common phase. The middle 90% is a pointwise scenario band, not a confidence interval. It excludes possible systematic HUD bias, other pointing models and measurement-window uncertainty. Varying model structure could change the result. The 50 px horizontal count in log.txt is illustrative only.
- The previous 179 px maximum referred to eight interior checks. Re-evaluating the previous path at 46 interior positions gives a maximum near 195 px. These are distinct from the forward test. A poor fit does not prove acceleration and similar endpoint displacement does not establish a physical trajectory.
