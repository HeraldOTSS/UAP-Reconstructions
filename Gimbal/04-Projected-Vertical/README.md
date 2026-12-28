# Which way is up in Gimbal?

**Study 04 · 28 December 2026 · Version 1.1**

[Read the eight-page paper](paper/Projected-Vertical.pdf) · [Word edition](paper/Projected-Vertical.docx) · [Measurements and methods](replay/) · [Sources and limitations](SOURCES.md)

If a fighter banks 30°, should a camera looking out over a wing show 30° of tilt? Turning a frame by the wrong amount can turn part of a sideways cloud shift into apparent downward movement. The paper starts with this geometry and explains how projected vertical (PV) entered the Gimbal discussion.

On the same Gimbal cloud matches, PV and Horizon Angle give the two smallest aggregate errors. They finish 0.002 pixel apart. Both yield much less apparent drop than a full bank correction plus a pitch term. The relative-motion test cannot determine the absolute zero of roll. No target trajectory enters these scores.

Two comparisons limit the claim. PV predicts more late rotation than the measured sea texture in GoFast, and less rotation than the tracked clouds in PR069. The instrument and cue mapping in PR069 remain uncertain. These results do not identify the ATFLIR control software.

## Reproduce the five tables

From the repository root, use a fresh Python 3.12 environment. The default check works offline once dependencies are installed. Enable assertions.

```sh
python -m pip install -r Gimbal/04-Projected-Vertical/requirements.txt
python Gimbal/04-Projected-Vertical/verify.py
```

To inspect intermediate tables, give a new output directory. The optional last two commands regenerate the charts.

```sh
python Gimbal/04-Projected-Vertical/verify.py --out pv-run
python -m pip install matplotlib==3.10.8
python Gimbal/04-Projected-Vertical/figures.py pv-run
```

The verifier checks file digests, expands the compressed CSV files in a working copy, runs five calculations and compares the paper’s numeric tables with the results. It checks every numeric result cell in Word and looks for the same decimal values on the corresponding PDF pages. It also constructs aircraft up from the wing and nose axes, compares the vector result with the expanded expression and checks invariance to a fixed offset. These are implementation checks on the same measurements.

| Paper | Inspect in the output directory | Question |
|---|---|---|
| Figure 1 | look.png | What happens when the view swings to the side? |
| Table 1 | gimbal/results.csv, pairs.csv, blocks.csv, strain.csv | Can each model predict held-out cloud patches? |
| Figure 2 and Table 2 | gimbal/paired.csv, comparison.csv, blocks.csv, advantage.png | Does PV improve over bank plus pitch on the same cloud patches? |
| Figure 3 and Table 3 | gimbal/pan.csv, panorama.png | How much does orientation change the stitched path? |
| Table 4 | controls/go.csv | What changes with a trial lens correction? |
| Figure 4 | controls/sea_raw.csv, sea_trial.csv, late.png | Do small angular misses accumulate in GoFast? |
| Table 5 | controls/motion.csv, measured.csv, grid.csv, pr_results.csv.gz | Does the six-second PR069 cloud turn fall inside the modeled range? |

## Reading the tests

- **Paired comparison added in version 1.1.** Page 4 compares PV (Human Horizon) with the additive formula. Horizon Angle is a separate rule. The new script paired.py recomputes 615 pairs from the coordinates with explicit column omissions and verifies each sum of squared errors against score.py. It then intersects the starting frame and x,y coordinates across all three spacings, keeping the same training and withheld patch locations across gaps. Of 2,146 common starts, 2,141 survive the requirement that every held-out column leave two or more training patches. This post hoc check favors features that remain trackable and reuses the original data. It cannot provide an independent validation. A zero in the step column means all spacings pooled.
- **Reading Figure 2.** Subtract PV RMS from additive RMS within each window. Exclude boundary-crossing pairs only for the within-window plot. The separate influence check on page 3 excludes pairs touching the omitted interval and rescores everything else. The 38 overlapping sensitivity runs are not confidence limits. The same observations are shared across frame pairs and windows.

- **Gimbal.** The primary comparison rotates the starting matches, fits translation on the other columns and pools squared distances over the omitted patches. Separate columns are defined by starting x. Column training sets overlap. The seven input settings include a smoothed azimuth, an alternative display measurement, timing shifts of three frames either way and two joint pitch, elevation and speed changes. The alternate display series substitutes −19° at frames 662–664. Inspect score.py for each setting. The influence check omits pairs touching each 50, 100 or 200 frame block in turn, including partial end blocks. It does not create independent recordings.
- **Panorama.** This uses the same attitude and patch files as [study 03](../03-Range-Argument/audit/data/). Correlation must reach 0.72. Start with displacements within 8 pixels of their median. Four iterations estimate a small spin and subtract it before taking the median shift. Update the selection within 4 pixels when at least three survive. Use the same shifts for every orientation. The result is a registered path, not an attitude measurement.
- **GoFast.** The primary series uses filtered 25-pixel windows, four frames apart. The input file retains candidate rows from frame 352 with keep = 1 and peak ≥ 0.5. Require 35 matches, at least five at y ≤ 140 and 25 at y ≥ 300. Restore starting points by subtracting half the bulk displacement from the grid coordinates. Three of 169 steps fail the screen. The last 20 are complete. No gaps are filled. compare.py applies the common narrow-field change of bearing correction. sea.py and geo.py instead match the center displacement on a spherical sea, estimate a small rotation around weighted midpoints with six passes and downweight residuals over 1.5 pixels. The two scores differ in geometry, fitted quantities, units and weighting. The trial radial adjustment inverts a radius multiplier of 1 + k r² about (320,240) for k = 4 × 10⁻⁷ per pixel squared. Its value was explored on this recording. It is not a calibration.
- **PR069.** The primary endpoint comparison uses the three-frame flow grid with columns omitted, 60 pairs and 1,221 features. The grid crosses six cue radii, four initial pitch parameters, three pitch drifts, two signs, three display center and forward-offset pairs and three speeds. See compare.py for the values and the cue inversion. The assumed cue mapping is unverified. Local level scores worse than all four alternatives throughout that primary grid. Among the remaining rules the lowest error changes with the assumed inputs. Counted grid wins have no probability interpretation. The four measured rotation totals use complete steps from two masks and multiple spacings. The tested extrema are descriptive.

The repository’s [first study](../01-Kinematics/) concerns flight inferences, its [second](../02-Optical-Rotation/) the rotation of the infrared image, and its [third](../03-Range-Argument/) the distance argument. This note addresses orientation of the background. Results share data across studies.
