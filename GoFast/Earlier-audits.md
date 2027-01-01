> Historical notes only. All page and table numbers below refer to the earlier r4 draft. Use README.md for this edition.

# Does projected vertical work over water?
Study 04 companion • review candidate 4 • 1 January 2027

Read PV-Companion-r4.pdf. Edit paper.md and run python make.py from this directory. The source is Markdown with single-line table rows, ~ captions and !turn, !sample and !lag for Figures 1–3. The renderer reads pairs.csv inside the texture ZIP and reads readings.csv from the comparative rerun and predictions.csv from timing transfer. Set FONT_DIR to a folder containing DejaVuSans.ttf and DejaVuSans-Bold.ttf on systems without the default Linux path. This bundle supersedes no published tables. REVIEW.md records the editorial and evidentiary checks.

## Where to start

There are 16 evidence archives in data. The nine earlier packages retain the basis for Tables 1–3, Figure 1 and Table 7. Seven additions cover the display, flight and elevation work. For a short audit read GoFast-Comparative-Rerun, GoFast-Acquisition-Audit, GoFast-Timing-Transfer and Gimbal-Elevation-Audit first. The remaining three additions document how we found and corrected the earlier sampling assumption. Keep the packages separate because several use identical filenames for different data.

**Correction.** The Flight and Coordinate reports test strict every-frame bins. Their conclusions, including the 81.6 m bound, apply only to that counterfactual. The sampled comparison on pages 6–7 replaces that inference. Raw measurements are retained in the original ZIPs, including earlier interpretations. This draft revises the unpublished companion. Study 04 remains a separate edition.

## Revision 4 additions

The 16 source archives are unchanged. Run python check.py before any regeneration. See REVIEW.md for the two readings, prior contributions and verification limits.

* **Table 3 scale check.** Select the Figure 1 series, then frames 408–964 inclusive with both endpoints inside. Take the square root of the mean squared observed turn, with no subtraction. This retrospective zero-turn benchmark is 0.3134° in recorded coordinates and 0.2708° for the trial. A Level prediction still includes perspective. The all2 sensitivity series uses two-frame spacing. Compare rules within a setting only.
* **Table 4 and the timing grid.** Copy rescore.py beside run.py in GoFast-Comparative-Rerun. Run python rescore.py there. It projects the original patch coordinates through all 792 saved paths, reuses the fitted offsets and checks pixels, angular, net and observed to an absolute tolerance of 1e-7. The complementary verify.py checks peak and centerRMS to 1e-6 and enforces the angle bins. Neither script reoptimizes the paths.
* **Figure 3.** In GoFast-Timing-Transfer/predictions.csv, plot frame versus elResidual where model=sync and phase=test. The outer verifier checks all 88 predictions against El and the separate post-lock RMS scores. The reference tilt trial uses reference_error.csv in the elevation archive. These are different reconstructed series from the earlier Coordinate Audit chart.
* **Table 9.** The previous check compared every ramp to −2°. That answers a different question for the −1.8° starts. The old counts (47, 12, 0, 0, 0) remain in check.py. For the matched comparison copy fixed18.py to Gimbal-Elevation-Audit and run python fixed18.py there. It is the fixed −1.8° subset adapted from horizontal.py. Keep the 50 fixed −2° rows from horizontal.csv with start = −1. Combine them with fixed18.csv. For each of the five onsets subtract the fixed vertical RMS from the ramp vertical RMS at identical base, rule, direction and gap. The median of differences, in pixels, is +0.46, +3.61, +5.85, +7.75 and +9.82. Strictly negative differences number 45, 10, 0, 0 and 0. The calculation weights each of 615 frame-pair means equally. The fixed control at −1.8° is a retrospective addition. It uses no new observations.

## Fast verification

Extract the outer archive. Run python check.py using Python 3.11 or later with assertions enabled. Standard library only. It checks hashes and ZIP integrity, computes the PV comparisons and orientation differences, checks key results and reads the per-step figure totals. For each window the six integers count PV wins on angular and pixel error respectively against Additive, Horizon and Level, each out of 16. The primary sequence is 16 16 0 0 11 1. No randomization or probability interpretation is intended.

## Reproduction from measured features

Extract each data ZIP into a separate writable folder named after the ZIP. Run each command inside the stated folder. To preserve hashes, do this on copies. Use Python 3.12 and pip install -r requirements.txt from this companion. Set OPENBLAS_NUM_THREADS=1. Use unrounded data, then round to the number of printed decimals. The headless OpenCV and FFmpeg dependencies in the individual extraction notes are optional for remeasurement from video. A difference of half a last printed digit matters to a rounded table check. It has no established physical significance.

1. Projected-Vertical-v1.1 • python Gimbal/04-Projected-Vertical/verify.py. This checks 58 numbers against the published edition including Table 1 of the companion, from the study's Tables 1 and 3. In replay/gimbal see score.py for local windows and block removal, pan.py for the angle convention and bow. The page 1 comparison uses pan.csv from Gimbal-Free-Clouds-Audit plus the GoFast calculation in check.py. Mean absolute differences use Gimbal frames 0–1030 every tenth frame and GoFast 408–964 every frame, imported bank, quadratic interpolation. Read SOURCES.md for origins and links.
2. GoFast-Clean-Audit and GoFast-Bank-Check document display and patch measurements. See readings.csv and ocean.csv, and bank20.csv (imported and measured columns only). Follow the separate README instructions for optional source extraction. The third slope-adjusted bank channel was excluded. The common wind and height assumptions belong to the constrained checks. No target identity is inferred.
3. GoFast-Stage-A-Audit • python compare.py. Table 2 uses scores.csv with series imported, tracking smooth25, period primary, absolute and centered. Offset is addOffset. GoFast-Pointing-Audit • python sea.py. The direction-convention check uses fits.csv with bank imported, pitch 3.6, mode LL, motion drift and free, column cv. It alternates held-out display transitions and uses steps of 1 degree or 0.1 NM. Section 3 compares different questions, not a percent reduction between tests.
4. GoFast-Texture-Audit • python study.py then python report.py then python chart.py then python control.py. Table 3 uses scores.csv source smooth25_4, imported, quad, fov 0.7, primary, angularRMS and px, both lenses. Trial inverse radial coefficient 4e-7 per pixel squared. Measured patches use a 25-pixel window in the filtered baseline. See study.py for fit weights, minimum patch coverage, strip split and right/down sign conventions. Heading change uses 369 knots and the bank estimate. Lens trial is a sensitivity case. Comparisons group by tracker, bank and lens while keeping interpolation quad and FOV 0.7. Rejected starts 632, 636 and 780 contribute nothing in the primary four-frame run. Primary = 408–965, turn = 460–588, steady = 588–964, late = 948–1028, extended = 368–1028, with both endpoints required inside. Figure 1 cumulatively sums observed or predicted in pairs.csv, lens 0. It displays four predictions for legibility. Bank alone is in Table 3. The 734 rows in deletion.csv come from chart.py, which drops blocks of step starts. The assertions in control.py concern transformed point correspondences only.
5. Gimbal-Free-Clouds-Audit • python fit.py then python chart.py. The printed free rigid held-out error uses ordinary least squares, fitting all columns except the scored one. The accumulated rigid and affine angles use robust fitted links across all three spacings in paths.csv (rigid0 and affine0). Their angle histories are estimates of apparent texture motion. Reference-frame signs are defined in the package.
6. Gimbal-Deck • python test.py, python render.py, python follow.py, python extra.py, python rules.py, python compare.py, python plot.py in order. Table 7 uses results.csv rows fixed, flat2000, sphere2000 and recorded (rotation_deg, sweep_deg), plus render.py output. Compare the RMS on cumulative angle samples in compare.py. Camera pose uses the PV series, with smoothed azimuth and assumed 2 degree depression. The rendered control matches synthetic patches with known coarse translation. It does not duplicate the Navy imaging chain. Additional sensitivity scripts and logs are documented in Replay.md. This curated deck ZIP omits private project notes.
7. Gimbal-Expansion-Audit • python expansion.py, python slices.py, python predict.py, python graph.py. See summary.csv and the maximum absolute difference in up in paths.csv between full2000 and no_radial2000. Those paths first align their respective endpoints. Forward and sideways controls preserve the local pointing history. No additional target data enter either simulation.

## Prior contributions and scope

[1] [Study 04 pinned edition](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/38774161c0f97bfed885e289412a6867c2ef9898/Gimbal/04-Projected-Vertical) contains the original Gimbal results, code, provenance and an earlier GoFast comparison. For GoFast the earlier model adjusted pointing to match the center with prescribed platform displacement. The revised model holds the sightlines and solves for a displacement over a plane. Its different mask, texture fit and sampling also preclude a direct comparison of totals.

[2] [Peings and von Rennenkampff, v2](https://arxiv.org/abs/2306.08773v2) examined possible flight paths. A close path being geometrically possible is distinct from a particular mosaic establishing the needed elevation. We do not test their entire reconstruction here.

[3] [Navy recordings](https://www.navair.navy.mil/foia/documents). GOFAST SHA-256 02ec3458ad40d9db1d5385291c3fba53bfa7cf68113335a58e602967784cd559. GIMBAL SHA-256 8d260919fb0d31d4376aae522b17dd71292b25d916252a932912ebe6154f2477. No video included. The Gimbal cloud measurements are reused. The elevation digit screening starts with the Navy video and retains its digest, crops and correlation log.

[4] [Logicbear’s observer](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276183), [West’s implementation](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276284) and [vector form](https://www.metabunk.org/threads/gimbal-derotated-video-using-clouds-as-the-horizon.12552/page-2#post-276445) precede this analysis.

[5] [Sitrec2 geometric functions](https://github.com/MickWest/sitrec2/blob/8479a95c884e5ca540dddf3636c65400e4d16377/src/JetUtils.js), [GoFast readings](https://github.com/MickWest/sitrec/tree/main/data/gofast), [Gimbal survey](https://github.com/MickWest/Gimbal-Analysis/tree/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Studies/Reconstruction/survey) and [Katana provenance](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Studies/Katana/PROVENANCE.md) including Zaine M. See REVIEW.md for the source checks and additional links.

[6–8] The numbered steps above map the project audits to the paper. These are exploratory analyses of shared recordings. No result validates a sensor algorithm, a specific target path or a calibrated absolute roll.

## Additions in revision 3

Use the inner README in each extracted directory for the original command sequence. Python 3.12 and the listed dependencies support the numerical checks. The optional video extraction steps require FFmpeg and, for GoFast, OpenCV as listed in the individual audits. No source download or third-party package is needed by the outer check.py.

| Reference | Package and entry points | How to check the claim |
|---|---|---|
| [9] | GoFast-Flight-Check | flight.py and invert.py diagnose the free shifts. The effective residual is conditional on the sightline and cannot be read as measured wind. |
| [9] | GoFast-Coordinate-Audit | frames.py, validate.py and validation.txt check signs, projection and inversion. bounds_PV.csv documents the superseded strict test. |
| [9] | GoFast-Display-Audit | digits.py reads readings.csv. The final ambiguous elevation is omitted. cadence.py and cad0–2.csv explore update and timing choices. Figure 2 uses the matching readings in the rerun. |
| [10] | GoFast-Comparative-Rerun | Run python verify.py to reproject saved solutions. For a new optimization follow run.py, lead.py and extra.py. Table 4 uses results.csv case 1, mode 0. The comparison with a fitted rotation uses mode fit. Case 0 supplies the earlier control. Case 111 in lead.csv uses a 24-frame lead, nearest azimuth and signed floor elevation. |
| [11] | GoFast-Acquisition-Audit | Run timing.py and stress.py from ocean.csv. Table 5 uses timing.csv with method lk, rule PV, offset 0.0, bases 125 and 233. Also check offset 20.54 at lead 24. stress.csv records passCount for each interval separately. |
| [12] | GoFast-Timing-Transfer | Run verify.py to check ocean reprojection, score and split. Table 6 uses scores.csv main and predictions.csv. For each axis take max(0, absolute residual minus 0.5°), then pool the squared values before taking the square root. See omit.csv for instability. |
| [13] | Gimbal-Elevation-Audit | For the GoFast perturbation see reference_error.csv and check.py. For Gimbal see digits.png, digits.csv and results.csv. Table 8 filters min ≥ −2.5 and max ≤ −1.5. Follow the revised Table 9 comparison above. The other five onsets each have two initial values. Additional range and reversal files are exploratory context outside this paper. |

### Reading the variables

Level in the data means Uncorrected, Horizon means Horizon Angle, and Additive means Bank + pitch (also called Bank + Angle in earlier notes). The GoFast implementation in study.py uses azimuth positive right and elevation positive up relative to a level, heading-aligned frame. Bank is positive right wing down. This is a modeling convention. The display does not independently establish its reference frame. The screen axes increase right and down. All video indices in this companion start at zero.

A positive lead in acquisition means the display precedes the image. Positive lag in the other two timing packages means older displayed information. Thus lead 24 and lag −24 describe the same timing hypothesis. The assumed update phase constrains digit conversion separately from timing. Lag changes which edge frames receive constraints.

Table 3 estimates translation independently for each pair. The tx and ty values describe water near image center. The spatial test refits that translation on training strips. Table 4 uses those center measurements to fit a sequence of directions, with a different solution per rule. Each NPZ key combines case, rule and mode, with 557 azimuth/elevation pairs. The grids reuse the same data. The outer check summarizes the stored angular scores. The inner verify.py recomputes geometric errors, while a full angular rerun requires the scoring code in run.py. A target path would additionally require range and a model linking the target to the sightline. No bird identification or recovered target path is claimed.

### Other source context

[AARO GoFast methodology, Appendix A, printed page 14, note 7](https://www.aaro.mil/Portals/136/PDFs/case_resolution_reports/AARO_GoFast_Case_Resolution_Card_Methodology_Final.pdf) discusses a change threshold for its speed calculation. That precedent does not determine the conversion rule, time alignment or camera calibration for this test. Patent references in the display archive provide context only.

## Commands for replay from a fresh extraction

Run from the root of a fresh extraction. Use a separate directory for each audit to avoid collisions. The original measurements are sufficient for these commands. On a system with Python 3.12, DejaVu Sans, unzip, sha256sum and the pinned dependencies, these checks should finish with no failed assertions. Rendering can produce different PDF bytes with different fonts or library versions.

```bash
set -e
python check.py
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python make.py
mkdir replay4
for file in data/*.zip; do
  unzip -q "$file" -d "replay4/$(basename "$file" .zip)"
done
cp fixed18.py replay4/Gimbal-Elevation-Audit/
cp rescore.py replay4/GoFast-Comparative-Rerun/
(cd replay4/Projected-Vertical-v1.1 && python Gimbal/04-Projected-Vertical/verify.py)
(cd replay4/GoFast-Stage-A-Audit && python compare.py)
(cd replay4/GoFast-Texture-Audit && python study.py && python report.py && python chart.py && python control.py)
(cd replay4/GoFast-Comparative-Rerun && python verify.py && python rescore.py)
(cd replay4/GoFast-Acquisition-Audit && python timing.py && python stress.py)
(cd replay4/GoFast-Timing-Transfer && python verify.py)
(cd replay4/Gimbal-Free-Clouds-Audit && python fit.py)
(cd replay4/Gimbal-Deck && python test.py && python render.py && python follow.py && python extra.py && python rules.py && python compare.py && python plot.py)
(cd replay4/Gimbal-Elevation-Audit && python horizontal.py && python fixed18.py && python check.py)
```

For a full numerical refit use the per-package commands in the sections above. The three solver scripts run.py, lead.py and extra.py precede verify.py in a fresh optimization. Run the package-specific hash checks before overwriting results. The historical packages are snapshots. Where an older readme refers to a previous package, use the outer evidence map. In particular use Gimbal-Free-Clouds-Audit for the original cloud estimator referenced by Gimbal-Deck/Replay.md. The deck package is curated, with its integrity covered by the outer manifest. Internal hashes identify supplied bytes and do not authenticate the measurement assumptions.

The outer verifier uses half the last printed unit for rounded comparisons with a small allowance for floating point in some four-decimal checks. For a regenerated Table 9 use the rounded counts and medians above. Numerical variation or decoding changes near selection thresholds warrant examining the changed matches. The full direction and timing reconstructions are exploratory and use common data. No uncertainty interval is implied by printed precision.
