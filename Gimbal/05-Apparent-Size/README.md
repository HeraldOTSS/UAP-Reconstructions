# Apparent Size and Range Inference in the GIMBAL Infrared Video

[Main paper, R4](paper/Gimbal-Apparent-Size-R4.pdf) · [Technical supplement, R4](paper/Gimbal-Technical-Supplement-R4.pdf) · [Paper in Word](paper/Gimbal-Apparent-Size-R4.docx) · [Supplement in Word](paper/Gimbal-Technical-Supplement-R4.docx)

**Does the infrared patch grow at the right time?** In frames 700–759 and 971–1030 the median area changes from 239 to 240.5 pixels, a gain of 0.63%. A fixed projected outline predicts 23.29% on the published 8 nautical mile path, 25.68% on the revised 7.5 mile example and 2.54% on the level 24.7 mile path. The long axis shrinks while the short axis grows.

That comparison favors the distant path under geometric scaling. Over the longer black-hot sequence, all eight tested point responses give lower average area errors on the published nearby path. Those optical settings also predict too much late growth there. The recording supplies no calibrated relation between patch area and distance. No radar trackfile enters these tests. The maneuver constraints reflect a reported account.

[Mick West documented the timing discrepancy](https://github.com/MickWest/Gimbal-Analysis/blob/83df7a063e0060b382617772db42510e38272e15/Claims/Growth.md). This study revisits it using the same recording and [Peings and von Rennenkampff’s reconstruction](https://arxiv.org/pdf/2306.08773v2). The analyses share inputs, including [West’s survey](https://github.com/MickWest/Gimbal-Analysis/tree/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Studies/Reconstruction/survey), [optical measurements](../02-Optical-Rotation/) and [orientation work](../04-Projected-Vertical/). Supplement F explains prior contributions and ChatGPT’s role in analysis, code, figures and drafting. Third-party materials retain their own terms.

## Check the saved results

This release completes the consolidation described as pending in supplement G. Both documents are unchanged. The ten ZIPs contain computational files from the working archives with fresh manifests. Working notes, duplicate graphics and console logs are omitted. The historical PRI labels identify calculations. In the range tables, PRI3 means the published 8 NM replay.

From this directory use Python 3.12 with assertions enabled in a virtual environment. Only NumPy and pandas are needed for the saved-data check.

```sh
python -m pip install -r requirements.txt
python verify.py --extract work
```

Omit `--extract work` for verification alone. Extraction requires a new directory. The check hashes the release and all 1,624 audit files, then checks the window medians, axes, switch correction, geometric predictions, block errors, grid, optical comparisons and held-out cloud scores. It does not refit the models. Use fresh extracted copies for reruns because scripts write results in place. Each folder includes its own SHA256SUMS.

## Trace a result

| Archive | Where to look |
|---|---|
| [Polarity](audit/Gimbal-Polarity-Audit.zip) | Start with frames.csv, method 60, and tracks.csv. Frame indices start at zero. Frame 371 is excluded. See growth.csv, phases.csv and comparison.csv for the switch and Table E3. |
| [PRI3](audit/Gimbal-PRI3-Audit.zip) | Original 8 NM replay, positions.csv, intervals.csv and speed plot timing. |
| [PRI4](audit/Gimbal-PRI4-Audit.zip) | Predecessor straight tracks and smoothed 8 NM solutions used by the cloud comparison. |
| [PRI5](audit/Gimbal-PRI5-Audit.zip) | Cloud fits, sightlines, residuals, summary.csv and blocks.csv. |
| [PRI5A](audit/Gimbal-PRI5A-Audit.zip) | Frame measurements, range histories and gain tests behind the initial area comparison. |
| [PRI1 Assessment](audit/Gimbal-PRI1-Assessment-Audit.zip) | Adjusted paths and ordering of events. Select start 7.5 and closure below 7 in retuned.csv. |
| [Ellipse Review](audit/Gimbal-Ellipse-Review-Audit.zip) | Filter wide.csv.gz to 10–20% closure for Figure 10. Window sensitivity, injected masks, background controls and late localarea in response.csv for Figure 14. |
| [Timing](audit/Gimbal-Timing-Audit.zip) | Table D1 and Figure 11 use closed.csv and closedpaths.csv. Figure 11 uses ID 13. See independent.csv for free normalization and series.csv for Figure 13 and Table E2. |
| [PRI5C](audit/Gimbal-PRI5C-Audit.zip) | Engine separation projected onto the image and paired-source simulations. |
| [PRI3 Optical](audit/Gimbal-PRI3-Optical-Audit.zip) | Section E.2 compares shape errors for single and unequal paired sources. |

The [retrospective timing plan](timing-plan.md) records the intended tests on previously explored data. It specifies median absolute percentage error. Timing/scoring.py saves both median and mean absolute errors. Figure 13 and Table E2 use the **mean** across scored blocks, then the median across eight optical settings for the point-response summary. The shifted stop and free normalization tests were follow-ups. No segment was blind.

## Rebuild figures and measurements

Supply the original [Navy WMV](https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/2020-04/2%20-%20GIMBAL.wmv) separately. Its SHA-256 is `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd`. Use absolute paths and FFmpeg 7.0.2 for the reference decode. Different decoders can change borderline pixels. The following commands assume a Linux shell.

```sh
export VIDEO=/absolute/path/to/GIMBAL.wmv
export FFMPEG=/absolute/path/to/ffmpeg
export MPLBACKEND=Agg OPENBLAS_NUM_THREADS=1
python figures.py work "$VIDEO" figures "$FFMPEG"
cd work/Gimbal-Polarity-Audit
python measure.py "$VIDEO" "$FFMPEG"
python measure.py "$VIDEO" "$FFMPEG" alternate
python analyze.py
```

The figure script renders f1.png through f14.png from the recording, tables and illustrative geometry. Some annotations and summary bars use rounded values from the paper. Use the verifier and analysis tables to check those values.

## Rerun individual calculations

Each archive includes its own saved inputs. Start each row in the corresponding extracted directory. Run each listed Python script with `python` in order. **Video** means append `"$VIDEO" "$FFMPEG"` to that script. The cloud fits and optimization sweeps can be expensive. Solver versions may change the last digits or select different equally good paths.

| Folder key | Procedure |
|---|---|
| PRI3 | Follow the source replay below. |
| PRI4 | test.py → check.py |
| PRI5 | Run `bash run.sh`, `bash more.sh`, `bash final.sh` in order, then summary.py → invert.py → closure.py → check.py. These batches use six workers. |
| PRI5A | measure.py with video, repeat with the extra argument `alternate`, then stats.py → compare.py → gain.py → check.py |
| PRI1 Assessment | assess.py |
| Ellipse Review | grid.py → masks.py with video → robustness.py with video → controls.py → local.py |
| PRI5C | geometry.py → pairs.py with video → report.py |
| PRI3 Optical | test.py with video → score.py → pause.py → window.py → review.py |
| Timing | For saved paths run verify.py → certificate.py → summarize.py. For regeneration run bound.py → check.py → certificate.py → scoring.py → hold.py → response.py → paths.py → extreme.py → relax.py → closed.py → independent.py → verify.py → summarize.py. |

From work/Gimbal-PRI3-Audit, replay the pinned upstream code in a disposable checkout. The runner checks the source script and its data before execution.

```sh
git clone https://github.com/ypeings/Gimbal-UAP.git source
git -C source checkout 0ed79b37dafc5f263ee24102ba7cc41310e5180f
python replay.py source
```

For the optional speed chart comparison, save the linked v2 paper as paper.pdf here. Run `pdfimages -png -f 14 -l 14 paper.pdf ../fig` with Poppler, then `python figure_check.py`.
