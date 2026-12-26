# Rotation study | Reproducibility review
25 December 2026 · Audit of Draft 1 dated 24 December 2026. The final manuscript incorporates the findings below.

**Decision — ready to stage with this audit.** The recorded results reproduce. The evidence supports an optical explanation for the main outline conditional on a supplied rotation angle. It does not identify a physical cause, rule out source rotation or establish radar timing.

## What was rerun

The principal replication script completed in full mode from a fresh extraction. All 45 manifest entries matched, including inputs and scripts. The briefing cross-check reproduced its output. The document build reproduced the text on 12 pages and the five embedded figure images. All 80 numerical entries in four tables matched the recalculations and corresponding Word rows. Counts include the denominators of fractions and exclude labels.

| Computation | Execution evidence | Qualification |
|---|---|---|
| 8 original optical fits | 2,944 logged calls apiece, 23,552 total | Two source families, two clipping states, two seeds. The three ellipse motion laws share the same starting fit. |
| Controller search | 5,760 parameter combinations, 5,003 distinct complete angle histories | Multiple settings can produce the same history. |
| Impulse recovery | 640 distinct 11-frame sequences, 7,040 frames | 32 underlying trials reused under 20 settings. The headline short-pulse result uses 16 trials. |
| Exposure and memory | 20 point and 20 extended-source histories, 214 frames each | 40 distinct sequences. Positions and angles are supplied. |
| Conditional image scoring | 2,976 modeled block images, 2,376 distinct pixel hashes | Repeated frozen or coincident images count as evaluations. Recorded and template rows excluded. |

Counts come from an additional instrumented execution and the original source rerun. They verify what can be executed now. They cannot establish the date of an earlier unlogged execution. The instrumented check deliberately changes five source files. Its raw manifest check reports those five mismatches. Every other entry matched, including all listed numerical products. There were no mismatches in the unmodified run.

**Reproduction gap found and closed in this audit.** The original full command writes new patch matches but timing.py reads previously saved rawtwo.csv and processed.csv. The earlier parallax suite regenerated both tables byte for byte. A separate reduction of the new patch pairs recovered both 429-interval background series to within 0.00000008 pixel. The raw comparison still matched four markers. Users running the original command alone should treat the two tables as inputs.

## What the tests distinguish

A separate eigenvector measurement reproduced all 9,270 finite angles at six-decimal precision. A second optical implementation decoded the video, recentered the recorded patches, recalculated diffraction, filtering and convolution, and rescored 1,326 block/radius comparisons across 13 selected conditions. Maximum absolute RMS disagreement was below 0.00000001 gray level. Both implementations share the optical assumptions and fitted parameters. The second retains OpenCV for rotating the empirical template.

| Primary comparison at radius 13 | Pooled grayscale RMS |
|---|---:|
| Rotated recorded template | 11.35 |
| Turning optical response, point source | 15.63 |
| Co-rotating ellipse and optics | 18.75 |
| Earlier ellipse with symmetric blur | 19.60 |
| Point with controller supplying the angle | 22.36 |
| Ellipse turning under fixed aberrations | 43.32 |

The measured-angle point model wins the original clipped physical-model comparison by 16.63%. The rotated observed template fits better. Removing early clipping changes the point result to 15.79. Saturation is unresolved. The controller misses the pause at indices 951–978, with 18.82° RMS against 1.15° for a hold. The late upper rim offset is 29.3° in four observed blocks and 0.5° in the static point simulation. The 20 temporal point conditions reach at most 0.339° in absolute median offset. The depression detector can switch between minima.

## Sensitivity to optimization

The audit added seeds 37, 53, 71 and 89 to the two original seeds for both clipped families. Each new fit used the same reference and 2,944-call budget. The 23,552 additional evaluations are separate from the original count. The later blocks were already known. This is a retrospective stability check.

| Seed | Point | Best extended motion law | Point advantage |
|---|---:|---:|---:|
| 11 | 15.63 | 18.84 | 17.03% |
| 23 | 16.90 | 18.75 | 9.84% |
| 37 | 15.42 | 18.17 | 15.15% |
| 53 | 12.99 | 16.49 | 21.22% |
| 71 | 13.56 | 19.18 | 29.27% |
| 89 | 14.44 | 19.63 | 26.44% |

Selecting each family's lowest **reference** error across all six seeds chooses point seed 71 and ellipse seed 53. Their later scores are 13.56 and 16.49, a 17.76% difference using unrounded values. The original rule required 10% on the selected primary score and consistent direction across seeds. Seed 23 preserves the direction but falls below 10% on its own. The fixed-aberration rotating-source score ranges from 21.70 to 43.48. Quoting 43.32 as typical of all rotating sources would exaggerate the evidence. Equal evaluation budgets do not remove the disadvantage of searching more parameters. None of these comparisons estimates the probability of a physical cause.

## Timing, source attribution and limits

- The primary four hits occur in 15 of 429 circular offsets. Exact local jitter gives 4.38%. Changing the raw median width from 21 to 11 leaves three hits. Whole-region registration also gives three. These are exploratory controls on one previously examined recording. Index 1002 lacks a comparable fifth turn.
- The [published analysis, Figure 7 discussion](https://arxiv.org/pdf/2306.08773v2#page=11) distinguishes a ground minimum near 720 from motion against the wind near 900. The [presentation transcript](https://ufopedia.fyi/raw/articles/gimbal-video-analysis-transcript-2026/) makes a stronger timing claim. It also discusses a camera-fixed artifact. A test of rigid attachment to the displayed frame cannot exclude an evolving internal optical response. The transcript was checked as text. No original audio or synchronized radar was independently authenticated.
- On the one-based replay clock, the long turn spans 868–925 with midpoint 891. The ground component crosses at 773 and the air-relative along-track component at 947. Their offsets are −3.94 and +1.87 seconds from the midpoint. The average labeled 891 spans 881–981 and centers at 931. The sign of an along-track component is distinct from a minimum in speed or the sign of a component projected onto the wind.
- Across nine angle extractions, four supplied replay variants and an allowed two-frame alignment shift in either direction, the closest ground crossing is still 88 frames before the earliest onset and the closest air crossing 10 frames after the latest end. These margins describe the tested settings. They are not confidence limits. The replay tables were matched to West's source snapshot, and timing arithmetic was recomputed. The upstream flight solver was not independently reconstructed.

The original protocol is a local file, not externally timestamped preregistration. Reference selection, windows, settings and model forms remain conditional on earlier work. No new sensor calibration or observation was obtained.

## Decoder sensitivity

26 December 2026 · Follow-up to the final manuscript. See [reproduction instructions and fingerprints](REPRODUCIBILITY.md).

Two decodes of the verified Navy file differed at 499 of 316,723,200 grayscale samples across 235 of 1,031 frames. The alternate Windows fingerprint was reproduced on Linux. We rescored that alternate stream on Linux with the original optical parameters, angle histories and scoring windows held fixed. This isolates the effect of the changed pixels on replay. It does not test the effect of refitting the models.

Of 1,326 scores, 195 differed from the archive by more than 1e-8. These scores came from five block centers (900, 950, 955, 960 and 980). The largest absolute difference was 0.006313 gray levels. The [paired scores](data/decoder-comparison.csv) give the model, clipping flag, zero-based center frame, radius in pixels, archived and alternate grayscale RMS, and absolute difference.

| Selected pooled RMS, radius 13 | Reference | Alternate |
|---|---:|---:|
| Rotated template | 11.345886 | 11.345830 |
| Point, clipped | 15.629222 | 15.629089 |
| Point, unclipped | 15.785063 | 15.784939 |
| Co-rotating ellipse, clipped | 18.746144 | 18.745986 |
| Controller, clipped | 22.357190 | 22.357136 |
| Rotating ellipse under fixed aberrations, clipped | 43.320463 | 43.320403 |

The ordering at radius 13 was unchanged. The clipped point advantage over the co-rotating ellipse rounded to 16.63% in both runs. One pooled score crossed a two-decimal rounding boundary. The unclipped point result at radius 13 reads **15.79** for the reference and **15.78** for the alternate. The paper retains the reference values. The separate sensitivity result leaves the interpretation of the comparison unchanged.
