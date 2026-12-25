# UAP Reconstructions

Two studies of the Navy’s Gimbal infrared recording examine what can be inferred from a moving cloud background and a turning infrared image. Each study includes its manuscript, measurements, code and verification instructions.

## Gimbal

| Study | Question | Paper | Data and methods |
|---|---|---|---|
| 01 · Kinematics | Does the increasing gap above the tracked image establish a change in flight path? | [PDF](Gimbal/01-Kinematics/final/Gimbal-Paper-One-Final.pdf) · [Word](Gimbal/01-Kinematics/final/Gimbal-Paper-One-Final.docx) | [Verify 13 tables](Gimbal/01-Kinematics/) |
| 02 · Optical rotation | Does the image turn establish physical rotation or coincide with a modeled reversal? | [PDF](Gimbal/02-Optical-Rotation/paper/Gimbal-rotation-manuscript.pdf) · [Word](Gimbal/02-Optical-Rotation/paper/Gimbal-rotation-manuscript.docx) | [Verify 4 tables](Gimbal/02-Optical-Rotation/) · [Audit](Gimbal/02-Optical-Rotation/AUDIT.md) |

**Kinematics.** The measured separation grows by 8.90 pixels in 121 frames. The inferred motion depends on which cloud features serve as references. The study compares the same flight geometry against several choices of reference.

**Optical rotation.** Given the measured orientation, a rotating optical response reproduces much of the outline and misses a changing feature of the rim. In the tested eight-nautical-mile replay, the ground and air velocity components along the track cross zero on opposite sides of the long turn. The replay cannot establish radar timing.

## Check both papers

From the repository root, use Python 3.12 in a fresh virtual environment with assertions enabled.

```sh
python -m pip install -r Gimbal/01-Kinematics/requirements.txt
python verify.py
```

The two saved-data checks share the same core dependencies. They compare 259 numerical entries with the manuscripts and check the archived results. They do not rerun every simulation. For measurements from the original video, follow the [rotation study instructions](Gimbal/02-Optical-Rotation/README.md) for additional dependencies and FFmpeg.

The [original Paper One layout](https://github.com/HeraldOTSS/UAP-Reconstructions/tree/e3c28ee3febf98f7c1c38dac4438f9842854c6e1) remains available for earlier citations. Its study files now live under Gimbal/01-Kinematics.

## Review and attribution

Both studies use the same recording. Their results are dependent. Each study documents its use of Navy imagery, [Mick West’s work](https://github.com/MickWest/Gimbal-Analysis/tree/9ec689208a734d434c8cc8e9e39e4c5a96fad058), and AI assistance. Third-party materials retain their own reuse terms.

For a reproducibility issue, include the commit, study, table or frame, frame numbering convention, software versions and the expected and observed values.
