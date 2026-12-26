# Apparent Rotation in the Gimbal Infrared Recording

*Image formation, camera motion and the timing of a reconstructed reversal*

**[Manuscript · Final](paper/Gimbal-rotation-manuscript.pdf)** · [Word](paper/Gimbal-rotation-manuscript.docx) · [Audit findings](AUDIT.md) · [Table checks](table-check.csv) · [Original protocol](PROTOCOL.md)

What turned in the image? An elongated optical response can turn even while the source maintains its attitude. This study tests how closely that explanation reproduces the recorded patch, how its turns relate to background motion, and when a specific flight reconstruction changes direction.

![The recorded image axis and lower-cloud disturbances. Shading marks the four turn windows.](shake.png)

**Read the two panels together.** The five largest separated background disturbances include one near each of four turn markers and an extra one near index 1002. An alternate background estimator matches only three turns. This association cannot establish which motion came first.

## Start with the audit

The final manuscript incorporates the sensitivity and replication checks from the audit of Draft 1. The audit describes the original calculations and the additional checks separately. The audit adds a separate axis measurement, a second optical scoring implementation, four new optimization seeds per clipped family, execution records and sensitivity checks. The public subset supports these checks without bundling the full historical research collection.

From this directory use Python 3.12 in a virtual environment. For saved-data verification run

```sh
python -m pip install -r requirements.txt
python verify.py
```

### Direct video checks

Start with the [Windows PowerShell and Linux instructions](REPRODUCIBILITY.md). They show how to select a tested FFmpeg executable without changing PATH. A correct WMV can yield different decoded frames. The [decoder comparison](AUDIT.md#decoder-sensitivity) reports the effect and the one rounding change. The default replay still requires the reference grayscale hash.

For direct video checks, install FFmpeg and obtain the [NAVAIR WMV](https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/2020-04/2%20-%20GIMBAL.wmv). Supply the file path. Both programs check the source SHA-256. A re-encoded copy will fail.

```sh
python axes.py /path/to/navy.wmv
python replay.py /path/to/navy.wmv
```

The first program measures nine sets of angles. The second rebuilds the conditional optical scores using the saved parameters and angle series. It requires the same decoded grayscale bytes. Neither command reruns the optimizer. The separate audit archive documents the optimization runs and the full reproduction procedure. Stored hashes alone cannot establish execution.

## Reading the evidence

- [Scores](data/scores.csv) give errors by block and model. The six reference centers run from 830 through 855. The 34 later centers run from 860 through 1025.
- [Timing](data/association.csv) contains all 27 estimator, median-width and tolerance combinations. [Motion](data/background.csv) contains two-frame displacements evaluated near the target.
- [Model clock](data/clock.csv) gives two signed components in knots from the supplied replay. Section 8 uses one-based labels. Other image measurements use zero-based indices.
- [Optimization log counts](data/calls.csv) link to eight fit logs. Each line in a fit log contains the parameter-vector and rendered-image hashes, in call order. [Additional scores](data/extra.csv) date from the later audit. See [data definitions](DATA.md).

The analysis credits [Mick West’s Gimbal-Analysis](https://github.com/MickWest/Gimbal-Analysis/tree/9ec689208a734d434c8cc8e9e39e4c5a96fad058) for the angle method and reference measurements, trajectory exports and earlier analyses. See [source notes](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Sources.md) and [Peings and von Rennenkampff](https://arxiv.org/abs/2306.08773v2). Navy imagery courtesy of Naval Air Systems Command. No endorsement is implied. AI tools assisted the analysis, code, writing and audit. No blanket license is claimed for third-party material.
