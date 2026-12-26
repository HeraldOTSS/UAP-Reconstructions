# Replaying the optical comparison

The original WMV and the decoded grayscale frames have separate fingerprints. Two FFmpeg builds can read the same WMV and return slightly different pixels. The default replay requires the reference pixels and checks all 1,326 scores at absolute tolerance 1e-8, with zero relative tolerance. A separate sensitivity test measures the effect of one known alternate decode.

## Run the reference check

Use Python 3.12 with assertions enabled. Save the [NAVAIR WMV](https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/2020-04/2%20-%20GIMBAL.wmv) as navy.wmv at the repository root. Start the following commands at that root. If you already have a Python 3.12 virtual environment named .venv, skip the first command. The optional imageio-ffmpeg package supplies a separate executable without changing the system installation.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
$video = (Resolve-Path .\navy.wmv).Path
Set-Location .\Gimbal\02-Optical-Rotation
& $python -m pip install -r requirements.txt imageio-ffmpeg==0.6.0
$decoder = & $python -c "import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())"
& $python .\replay.py $video .\local-replay-results.csv --ffmpeg $decoder
```

### Linux

```sh
python3.12 -m venv .venv
. .venv/bin/activate
cd Gimbal/02-Optical-Rotation
python -m pip install -r requirements.txt imageio-ffmpeg==0.6.0
decoder=$(python -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')
python replay.py ../../navy.wmv local-replay-results.csv --ffmpeg "$decoder"
```

Omit --ffmpeg and its argument to use the executable on PATH. The script prints the decoder version and, on success, the grayscale fingerprint and maximum score difference. Confirm exit code zero. The output CSV is optional. The existing axes.py measurement is separate and uses FFmpeg on PATH with -cpuflags 0. Its results are checked against the angle table. The replay uses saved fit parameters and angle histories. It does not rerun the optimizer.

## Tested configurations

| Platform and build | Grayscale result | Strict replay |
|---|---|---|
| Linux FFmpeg 7.1.6, Debian, default | Reference | 1,326 passed, maximum difference 2.84 × 10⁻¹⁴ |
| Linux FFmpeg 7.0.2, imageio-ffmpeg 0.6.0 | Reference | 1,326 passed, maximum difference 2.84 × 10⁻¹⁴ |
| Windows x64, imageio-ffmpeg 0.6.0 fallback (bundled 7.1) | Reference | Local run reported 1,326 passed, maximum difference 3.20 × 10⁻¹⁴ |
| Windows FFmpeg 9.1 full build from Gyan, default and limited CPU flags | Alternate | Stopped at grayscale check |
| Linux FFmpeg 7.1.6 with -cpuflags 0 | Alternate | Stopped at grayscale check |

The Windows results come from the local reproduction report. The successful run followed the fallback instructions. The executable banner was recorded only for the initial Windows build. The Linux tests reproduced both fingerprints. They do not isolate a single cause or predict behavior for every installation of a version.

## If replay reports a mismatch

1. A source mismatch means the file differs from the original release. Check the download before changing FFmpeg.
2. A grayscale mismatch means the WMV passed. Check the version and actual digest printed by the script. Try the explicit decoder above. Never edit the expected hash to force a pass.
3. For an unknown grayscale digest, record the command, OS, FFmpeg version, decoded length and both digests. Neither mode accepts unknown pixels.

| SHA-256 input | Digest |
|---|---|
| Released WMV | `78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd` |
| Reference grayscale | `1f1d6890808908719005e46988b31deb177c9378fe0d0a0585b77e2c50145bed` |
| Alternate grayscale | `dae77a3e166652569c4ac04276553e8c243500b73890320dda381207456ccd1f` |

## Reproduce the sensitivity test

Run from the rotation folder. If the Windows 9.1 executable on PATH produced the alternate fingerprint, use the following command. If PATH was changed temporarily, pass the full path of that executable with --ffmpeg.

```powershell
& $python .\replay.py $video .\local-alternate.csv --sensitivity
```

The Linux comparison used this command with Debian FFmpeg 7.1.6.

```sh
python replay.py ../../navy.wmv local-alternate.csv --sensitivity --no-cpu-flags
```

This mode requires the alternate fingerprint and checks the recomputed values against the alternate column of [decoder-comparison.csv](data/decoder-comparison.csv). Its log reports both the departures from the original and the agreement with the alternate run. In either output CSV, replay is the new calculation and archived is the original reference. Use distinct filenames.

The [audit note](AUDIT.md#decoder-sensitivity) explains the effect on Table 2. The regular python verify.py command checks the archived comparison without downloading the WMV or requiring FFmpeg.
