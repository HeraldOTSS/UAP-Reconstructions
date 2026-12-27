# PR051 | Paper and video audit
27 December 2026 • Eric Feldkamp

Read PR051-Paper.pdf first. The revised 65-second companion is PR051-Reconstruction.mp4, provided separately. The earlier 47-second demonstration in 07-Video is an input to the revision. The comparison uses the same event in differently edited recordings. The hypothesis under test is constant physical velocity. Neither agreement in distance nor a failure to match every position settles actual acceleration.

## Quick check in Windows PowerShell

Extract the complete ZIP first. Open PowerShell in the folder containing verify.py. With Python installed, run

    python -m pip install numpy scipy
    python verify.py

If your Windows installation uses py, substitute py for python. Use the same interpreter for both commands. The verifier checks the SHA-256 manifest, reruns the two main models in temporary folders, compares twelve output tables and checks the headline measurements. It uses archived inputs and requires no video downloads. The final message should be "Headline comparisons verified". Floating-point comparisons use a relative tolerance of 0.000001 and absolute tolerance of 0.00001. Exact manifest hashes refer to the unmodified package. Check before regenerating files. Work on a second extracted copy for optional reruns.

## Where to look

| Paper | Evidence and procedure |
| --- | --- |
| Figure 1 and Table 2 | 02-Control/positions.csv, early and final image strips, run.py. Cutoff 16, groups 0 through 2. |
| Table 1 | 01-HUD/PR051-HUD.csv and 04-Departure/control.csv plus sheet.txt. West equals sheet plus one near the event. Subtract endpoint readings and divide by frame intervals. |
| Background comparison | 02-Control/positions.csv, band columns, groups 0 and 2. 06-Sync/bands.csv compares the two edits. |
| Figure 2 | 04-Departure/controls.py and components.csv. Select start 1157, West 1206 and 1210, visible x and y. E and N retain the indicated coordinate updates. |
| Figure 3 | 03-Blur/model.py, summary.csv and profiles.csv. Use cutoff 16, padding 0 and both early passes. This test takes final image speed as an input. |
| Table 3 | 04-Departure/observed.csv and predictions.csv, long. Compare 05-Validation/prediction.csv, smooth. Direct uses 601 samples and the validation rerun uses 301. Small differences from discretization are expected. |
| Figure 4 | 05-Validation/validation.csv and envelope.csv, chart.py. The center forecast uses the last 16 rows. The combined band is pointwise. |
| Table 4 | 05-Validation/background.csv and prediction.csv. Mean absolute vertical residual in two strips versus mean Euclidean distance of the streak center. |
| Limits | 05-Validation/bounded.csv, trials.csv, digits.csv, grid.csv and log.txt. Rows marked nan indicate no simulated samples visible. Trial inputs are assumptions, not instrument specifications. |

## Optional image and publication checks

Install FFmpeg on PATH, then run python -m pip install numpy scipy matplotlib pillow opencv-python-headless reportlab. Read each folder's README and run its scripts from that directory. The scripts may fetch the public video, the West edit or the Corbell-watermarked copy from URLs in the source files. Full video inputs are excluded. If a link expires, use a local file matching the recorded SHA-256. Do not silently substitute a different encode. The website descriptions are not a chain of custody.

For the main image checks, run python extract.py and python verify_inputs.py inside 05-Validation on a working copy. These check separate sets of compact centers. The two versions of feature extraction differ slightly in filtering precision. Neither procedure authenticates the manual coordinate readings. Inspect hud.png, HUD-review.png and readings.txt. An unclear digit is not ground truth.

For the revised film run python update.py in 07-Video. This reuses the first 39 seconds of the original demonstration, updates navigation and rebuilds the comparison and uncertainty section from the validation tables and labels. It does not recreate the original demonstration from scratch. For the PDF run python paper.py at the root. The main narrative and rounded values are editorial text. Use verify.py and the table guide to check them. Font files in 07-Video accompany the rendering scripts under OFL.txt.

## Source links

- Official description https://www.dvidshub.net/video/1007707/dow-uap-pr051-syrian-uap-instant-acceleration
- Public file mirror https://realufo.org/doc/DOW-UAP-PR051
- Earlier clip and West edit https://www.metabunk.org/threads/pr051-syria-uap-2021-apparent-instantaneous-acceleration.14733/
- Public exchange https://x.com/blessedlyunwoke/status/2062949842809200871 . The argument summarized in the paper comes from supplied screen captures of the June exchange. This link is contextual and not a measurement input.
