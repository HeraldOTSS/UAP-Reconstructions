# UAP Reconstructions

This repository examines apparent motion in infrared recordings. See [Gimbal](#gimbal), [GoFast](#gofast) and [PR051](#pr051). Each has its own verification instructions.

## Gimbal

Four technical studies and a plain-language paper examine the Navy’s Gimbal infrared recording. For an introduction to the debate over distance, start with [the four-page range argument](Gimbal/03-Range-Argument/audit/papers/Gimbal-Range-Argument.pdf).

| Study | Question | Paper | Data and methods |
|---|---|---|---|
| 01 · Kinematics | Does the increasing gap above the tracked image establish a change in flight path? | [PDF](Gimbal/01-Kinematics/final/Gimbal-Paper-One-Final.pdf) · [Word](Gimbal/01-Kinematics/final/Gimbal-Paper-One-Final.docx) | [Verify 13 tables](Gimbal/01-Kinematics/) |
| 02 · Optical rotation | Does the image turn establish physical rotation or coincide with a modeled reversal? | [PDF](Gimbal/02-Optical-Rotation/paper/Gimbal-rotation-manuscript.pdf) · [Word](Gimbal/02-Optical-Rotation/paper/Gimbal-rotation-manuscript.docx) | [Verify 4 tables](Gimbal/02-Optical-Rotation/) · [Audit](Gimbal/02-Optical-Rotation/AUDIT.md) |
| 03 · Range argument | Does the curved panorama prove the object was nearby? | [PDF](Gimbal/03-Range-Argument/audit/papers/Gimbal-Range-Argument.pdf) · [Word](Gimbal/03-Range-Argument/Gimbal-Range-Argument.docx) | [Explore three charts](Gimbal/03-Range-Argument/) · [Audit ZIP](Gimbal/03-Range-Argument/Gimbal-Range-Audit.zip?raw=true) |
| 04 · Projected vertical | Which way is up when the fighter banks and the camera looks sideways? | [PDF](Gimbal/04-Projected-Vertical/paper/Projected-Vertical.pdf) · [Word](Gimbal/04-Projected-Vertical/paper/Projected-Vertical.docx) | [Verify 5 tables](Gimbal/04-Projected-Vertical/) · [Origins and scope](Gimbal/04-Projected-Vertical/SOURCES.md) |
| 05 · Apparent size | Does the infrared patch grow when the reconstructed paths predict closure? | [Paper](Gimbal/05-Apparent-Size/paper/Gimbal-Apparent-Size-R4.pdf) · [Supplement](Gimbal/05-Apparent-Size/paper/Gimbal-Technical-Supplement-R4.pdf) | [Verify measurements and models](Gimbal/05-Apparent-Size/) |

**Kinematics.** The measured separation grows by 8.90 pixels in 121 frames. The inferred motion depends on which cloud features serve as references. The study compares the same flight geometry against several choices of reference.

**Optical rotation.** Given the measured orientation, a rotating optical response reproduces much of the outline and misses a changing feature of the rim. In the tested eight-nautical-mile replay, the ground and air velocity components along the track cross zero on opposite sides of the long turn. The replay cannot establish radar timing.

**Range argument.** A simulated distant flight reproduces the apparent drop. In the nearby replay, the panorama has already made 98% of its drop while the source is still farther away than at the start. This challenges the explanation based on closing alone at a fixed height difference.

**Projected vertical.** Two orientation rules predict Gimbal cloud motion almost equally well. Both leave less apparent drop than the additive correction. Comparisons with GoFast and PR069 expose unresolved errors in opposite directions. See the [GoFast panorama comparison](#gofast) for the follow-up.

**Apparent size.** Late in the recording, measured area grows by 0.63%. A fixed outline predicts 23.29% growth on the published 8 NM path and 2.54% on the 24.7 NM path. Changing the optical assumptions can reverse the ranking over a longer interval.

### Check the five Gimbal entries and GoFast

From the repository root, use Python 3.12 in a fresh virtual environment with assertions enabled.

```sh
python -m pip install -r Gimbal/01-Kinematics/requirements.txt -r Gimbal/03-Range-Argument/audit/requirements.txt
python verify.py
```

The first two checks compare 259 numerical entries with the technical papers. The third checks the leveling and timing calculations, saved model outputs, charts and viewer data. The fourth recomputes the projected vertical comparisons from saved measurements in Gimbal, GoFast and PR069. The fifth checks ten archives and recalculates the principal apparent-size comparisons. The GoFast check verifies the companion files, recalculates the elevation and bearing scores and checks the heading sensitivity results. These checks do not rerun every simulation. For measurements from the original video, follow the [rotation study instructions](Gimbal/02-Optical-Rotation/README.md) for additional dependencies and FFmpeg.

The [original Paper One layout](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/e3c28ee3febf98f7c1c38dac4438f9842854c6e1) remains available for earlier citations. Its study files now live under Gimbal/01-Kinematics.

### Optical replay on Windows and Linux

All 1,326 optical scores reproduced within the original tolerance on both platforms using compatible FFmpeg builds. A second verified decode changed one pooled score at the last displayed decimal while preserving the primary ranking. See [decoder versions and setup](Gimbal/02-Optical-Rotation/REPRODUCIBILITY.md) and the [sensitivity results](Gimbal/02-Optical-Rotation/AUDIT.md#decoder-sensitivity).

### Gimbal review and attribution

All five entries use the same recording. Their results are dependent. Each study documents its use of Navy imagery, [Mick West’s work](https://github.com/MickWest/Gimbal-Analysis/tree/9ec689208a734d434c8cc8e9e39e4c5a96fad058), and AI assistance. Third-party materials retain their own reuse terms.

For a reproducibility issue, include the commit, study, table or frame, frame numbering convention, software versions and the expected and observed values.

## GoFast

[Can a GoFast panorama recover elevation?](GoFast/PV-Companion-r6.pdf) · [Panorama atlas](GoFast/GoFast-Panorama-Atlas-r6.pdf) · [Data, code and verification](GoFast/)

This companion to [Study 04](Gimbal/04-Projected-Vertical/) compares five ways of leveling the same Navy footage. At a starting elevation of −27°, Horizon Angle came closest to the displayed elevation history when aircraft travel was ignored. With travel included, Uncorrected came closest, but all five reconstructions ended too low. Projected vertical beat Bank + pitch in both comparisons.

The horizontal check uses displayed azimuth and an estimated aircraft turn. In one wind scenario, projected vertical recovered 21.54° of the estimated 21.71° leftward sweep while ending 4.79° too low. The comparison cannot identify the camera’s internal stabilization method.

Run `python GoFast/check.py` from the repository root to verify the saved results without downloading video.

## PR051

[Does the 2021 Syria video require instantaneous acceleration?](PR051/PR051-Paper.pdf)

A moving-camera reconstruction tests whether an object traveling at constant velocity can produce the apparent departure. The models reproduce the broad shift but miss individual streak positions.

[Watch the reconstruction](PR051/PR051-Reconstruction.mp4?raw=true) · [Browse the audit](PR051/audit/) · [Verification instructions](PR051/)
