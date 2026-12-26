# Does the curve in the Gimbal video prove the object was nearby?

**Audit companion to Draft 2 · 25 December 2026**

Open [START.html](START.html) in a browser after extracting the ZIP. The viewer works offline. The [four-page paper](papers/Gimbal-Range-Argument.pdf) is the supplied edition. Its numbers use positive for down and negative for up. At zero-based video frame 600 (20.02 seconds), compare these three quantities.

| Quantity | Change from the first frame | Where to check |
|---|---:|---|
| Frame center against the clouds, West’s bank plus pitch panorama | 0.353406° down | tilt.csv, bank_down |
| Same construction for a fitted distant flight | 0.348985° down | tilt-jet.csv, simple_bank |
| Predicted camera tilt from the nearby range history at fixed relative height | 0.012546° up | tilt.csv, fixed_down |

The first two rows compare panoramas. The last row predicts a physical angle. The paper compares the first and last only after granting the assumption that the panorama measures that angle. These rows cannot establish which flight occurred by comparing their errors. No time-tagged radar ranges are included.

## Reproduce the checks

Use Python 3.12 in a fresh virtual environment. From this folder, run the following commands. The first requires network access or locally cached packages. The other two run offline.

    python -m pip install -r requirements.txt
    python verify.py
    python charts.py

[results.txt](results.txt) records the expected checks. The verifier checks the SHA-256 manifest, recalculates the measurements below, compares all nine viewer series to the CSVs and compares the three PDF images to the source PNGs after scaling. The image test accepts a mean absolute difference below 5 on a 0–255 channel scale. It detects a wrong image and does not check the wording of a caption. The chart builder writes to rebuilt/ and leaves figures/ intact. In the build environment all three PNGs reproduced byte for byte. Fonts and rendering libraries can affect bytes elsewhere. SHA256SUMS excludes itself and the optional rebuilt/ directory.

## Guide to the evidence

All CSVs are in [data](data/). Figures are in [figures](figures/). All angles are in degrees unless marked otherwise. NM denotes nautical miles. The two panorama calculations use slightly different conventions. Keep them separate.

### Page 1 · Figure 1 · Which way is up?

[Study 1](papers/Gimbal-Paper-One-Final.pdf), §2 and Table 2. The inputs are ten-frame patch matches from corrected/patches.csv and the corresponding bank and azimuth samples from corrected/screen.csv in the earlier kinematics work. The supplied patches.csv retains unique ten-frame pairs at multiples of ten. attitude.csv holds the three required display columns. The checker filters matches at correlation 0.72, estimates translation and small rotation, and accumulates 103 shifts three ways. See verify.py for the pixel center, residual filters and equations. The assumed pitch parameter is 3.6°, scaled by bank, and elevation is −2°. Each result is checked against all 104 positions in navy_levels.csv, including sweep, drop and bow. The net drop is the endpoint change. Bow measures deviation from the line joining the endpoints.

Figure 1 uses 0.35° per 426 pixels. Figures 2 and 3 use West’s separately calculated 0.35° per 428 pixels and different sampling. The 0.358° and 0.361° estimates are related measurements of one recording. The small difference cannot be assigned solely to sampling.

### Page 2 · Controls and Figure 2 · Can a distant flight produce the curve?

Study 1 §5. In constant_controls.csv select simulated = projection and rule = additive. Those four fixed-elevation controls give the stated 0.245° to 0.344° range. The file also includes the other leveling choices. These saved controls establish a possible error mechanism. They do not determine the true camera orientation.

West’s tilt-jet.csv has 207 five-frame samples. The checker converts the additive y_px values in orientation_paths.csv back to degrees and checks the gap between the model and video against simple_dy_px. The simple model in straight-fit.json supplies the selected parameters in simple.json. Its initial range is 24.7066 NM and pitch is at the lower search boundary of 2°. The model camera ends 0.000664° higher. This is a net change. The viewing direction varies within the clip. West fitted the model to the same footage. The checker reads the saved projection and sightline outputs. It does not refit the aircraft or recover pixels from the WMV.

### Page 3 · Figure 3 · Does closing predict the timing?

Use figure6-height.csv and tilt.csv. West pairs video frame 600 with model label 601. The model uses 30 frames per second, the video 30000/1001. This is a provisional frame alignment. The starting 8 NM is stipulated in the reconstruction. It is not a recorded radar sample. Horizontal distance and slant range are different columns.

At a fixed height difference, multiply starting horizontal range by the tangent of the starting depression angle. Divide that height by each new horizontal range, take the arctangent and subtract the starting depression. The checker recalculates all 104 predictions using the full precision input. It checks the shared panorama samples against Figure 2. The 98% is 100 × 0.3534064 / 0.3612047. It measures the fraction of net panorama drop, not the fraction of the distance closed. The separate 8 to 6.8 NM illustration assumes horizontal distances. The replay ends near 6.93 NM slant range. Allowing a change of relative height changes the prediction.

### Page 4 · Why start with straight flight?

Study 1 §14, Tables 12–13. survey-pairs.csv contains 15 restricted and 15 relaxed comparisons. For family_reversal = relax, compare local_straight with local_reversal and path_straight with path_reversal. Lower wins. Use the refitted columns without old. The script ignores the winner flags. All four relaxed reversal wins used bankpitch. Only one of those four had both fits converge. This is a 20 NM versus 8 NM survey. Its reversal model differs from the published 2023 reconstruction. The 11–4 count is not a probability.

Study 1 §8, Table 6. The separate 24.34 NM fit is checked using smooth1030-upper.csv. Subtract the first gap from the last and repeat for edge38. The observed 8.90 pixels and predicted 13.93 pixels document the model’s overestimate. [Study 2](papers/Gimbal-rotation-manuscript.pdf), §§5–8, explains why image rotation cannot supply an independent range measurement. Its optical experiments are outside these checks.

## Source record and scope

1. [Peings and von Rennenkampff, version 2](https://arxiv.org/pdf/2306.08773v2). See pp. 3–5 for aircrew range, p. 8 for the assumed elevation change and Figures 6, A5 and A7 for the trajectories. The fixed-height test addresses a later explanation. The original paper allows altitude changes.
2. [Presentation transcript](https://ufopedia.fyi/raw/articles/gimbal-video-analysis-transcript-2026/), 04:13–05:37. The quotation on page 1 follows a secondary transcript. This package does not authenticate the audio.
3. [Mick West, Tilt.md](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Claims/Tilt.md). See the linked scripts tilt.py and tilt_jet.py for complete upstream rerun instructions. The selected columns from his exports are credited to West. The five original files matched the archived Files.sha256 entries. To check a separate checkout at that revision, run the following from the checkout root with the appropriate path to the digest file.

       sha256sum -c /path/to/Gimbal-Range-Audit/west-originals.sha256

   Those digests identify full original files. The compact excerpts here have their own digests in SHA256SUMS. See [source and reuse terms](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Sources.md).
4. [Kinematics and rotation verification subsets](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/9d8ccb91105b9c592dc02592da8bf284fface930/Gimbal). The two technical papers, joint upper trace and survey pairs come from this edition. Study 1’s earlier evidence archive supplies the patch-level inputs and fixed-elevation controls. The original recording is credited to Naval Air Systems Command. No endorsement is implied.

This is a selected numerical audit of one video, prepared with AI assistance. It excludes private working archives, raw video, earlier manuscripts and unrelated optical trials. Earlier runs share data. File hashes confirm consistency with the package manifest and cannot establish historical execution or physical cause.
