# Reference-Dependent Kinematic Inferences from the Gimbal Infrared Video

*Reassessing the Evidence for Anomalous Motion in the Gimbal Infrared Video*

**[Read the paper (PDF)](final/Gimbal-Paper-One-Final.pdf)** · [Word manuscript](final/Gimbal-Paper-One-Final.docx) · [Table audit](final/final-table-check.csv) · [Trajectory comparisons](report/tables/survey-pairs.csv)

The gap between the tracked signature and the visible top of the clouds grew by **8.90 pixels** over 121 frames. How much of that change measures target motion? This study examines the stitched “Katana” panorama and the three frames in Figure 9 of [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773v2).

## Why the reference matters

Lower-cloud registration follows recognizable patches between nearby frames. The upper boundary can sample a different part of the cloud field as the view moves. Treating its height as stable adds an assumption. With flight geometry held fixed, even the choice of earlier frames used to estimate that boundary changes the prediction.

![Figure 7. Measured gap and three estimates over video frames 819–939.](final/updated.png)

| Earlier frames used for the fixed line | Predicted gap increase | RMS error |
|---|---:|---:|
| 38 (primary) | 13.93 px | 2.88 px |
| 20 | 13.13 px | 2.54 px |
| 10 | 11.05 px | 1.48 px |

All three overpredict the increase. The updated curve in Figure 7 uses additional incoming observations. The model was fitted to lower-cloud motion, so a smaller error there cannot by itself establish the better flight path. A constant-altitude example reproduces the direction of both changes and misses their magnitudes. Four of 15 relaxed reversal comparisons favored reversal on both measures, including one where both solutions converged. See sections 9–15 for the controls and limitations.

## Verify the published numbers

From this study directory (Gimbal/01-Kinematics) with Python 3.12 in a fresh virtual environment, run

```sh
python -m pip install -r requirements.txt
python verify.py
```

The check validates file hashes, reconstructs 118 ordered sequence digests from 13,462 stored frame hashes, recalculates the three fixed-line results above from the [121-frame series](clean/joint/smooth1030-upper.csv), and checks 179 numerical entries across 13 tables with the PDF and DOCX. Use the supplied PDF because the parser depends on its layout. Constants and rounding tolerances are visible in [the checker](final/check_final.py).

This is a **verification subset**. It checks consistency using archived results. It does not regenerate pixel data, refit trajectories or establish independent replication. Hashes alone cannot prove that a simulation ran.

### Evidence map

| Location | Contents |
|---|---|
| [corrected](clean/corrected) | Frame correspondence, panorama and edge measures for Tables 1–4 |
| [joint](clean/joint) and [compare](clean/compare) | Model parameters, fitted traces and scores for Tables 5–8 |
| [residual](clean/residual) | Perturbations, boundary updates and controls for Tables 9–11 |
| [Survey details](report/tables/survey-details.csv) | 45 selected solutions used for the matched comparisons in Tables 12–13 |
| [Sequence index](report/tables/sequences.csv) | Each family and ID identifies a corresponding frame-hash CSV |

## Full replication archive

The separate file cited as [7] is `Gimbal-Paper-One-Evidence.zip` (397,929,603 bytes). Its [SHA-256 fingerprint](EVIDENCE.sha256) identifies the exact edition. If you have the ZIP, run `python check_archive.py /path/to/Gimbal-Paper-One-Evidence.zip` before extracting it into a fresh directory. Begin with its START.md. The archive includes earlier drafts and overlapping runs. Do not count those as additional observations. The published panel check also requires the version 2 article linked above.

The ZIP is distributed separately because it contains complete upstream snapshots and material with distinct reuse terms. This repository does not include that ZIP or grant rights to the upstream material.

## Sources and review

- [Naval Air Systems Command recording](https://www.dvidshub.net/video/956955/gimbal-uap). Navy imagery is credited in the manuscript.
- [Mick West, Gimbal-Analysis at the revision studied](https://github.com/MickWest/Gimbal-Analysis/tree/9ec689208a734d434c8cc8e9e39e4c5a96fad058) and [source and reuse notes](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Sources.md). The study draws on West’s matcher, flight geometry, feature data and survey. See the manuscript for the full contribution statement and AI disclosure.

For a reproducibility issue, identify the commit, page, table or frame, expected and observed values, and software versions. Distinguish zero-based WMV indices from one-based video frame numbers.
