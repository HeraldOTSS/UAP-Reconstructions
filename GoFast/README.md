# Can a GoFast panorama recover elevation?

Study 04 companion • review copy 6 • 1 January 2027

Read PV-Companion-r6.pdf first. GoFast-Panorama-Atlas-r6.pdf enlarges all ten photographic stitches and compares all five histories. The score comes from the successive image registrations that place the photographs. It does not come from measuring the length or curvature of the printed strip.

## Check the results without the video

Extract the entire packet. From this directory run `python check.py` with Python 3.11 or later. This checks the manifest, tests all 18 ZIPs and runs the older supporting checks before the revision 5 and 6 checks. The latter compare the nominal paths with archived predictions for both original cases, reconstruct the bearing reference, interpolate the paths, recalculate both paper tables on pages 5–6 and check the sensitivity counts. A passing result verifies consistency with the included measurements. It cannot certify the bank, optics, sea motion or display conventions.

| Paper | Evidence |
|---|---|
| pp. 1–2 | Earlier-review.md and Earlier-audits.md link the prior work. GoFast-Elevation-Results contains the original protocol, inputs, recovery and scoring scripts. GoFast-Clean-Audit supplies readings.csv. The Display and Comparative Rerun packages examine sampling. |
| pp. 3–4 and atlas | panorama/paths.csv gives current camera angles. footprints.csv gives image centers on the starting canvas. Each PNG corresponds to one rule and scenario. |
| pp. 5–6 | panorama/samples.csv gives each nominal comparison. scores.csv includes 315 combinations. GoFast-Heading-Audit documents the scenario background. |
| p. 7 | GoFast-Texture-Audit, pairs.csv and scores.csv. This uses a separate estimator with free shifts. |
| p. 8 | GoFast-Comparative-Rerun, GoFast-Acquisition-Audit, GoFast-Timing-Transfer. The earlier Coordinate and Flight checks assumed every frame supplied a fresh reading. Their strict feasibility limits apply only under that assumption. |
| p. 9 | Projected-Vertical-v1.1, Gimbal-Free-Clouds-Audit and Gimbal-Deck. Other cloud and timing material in the older packet is retained for provenance. |

Internal names are raw for the direct stitch, corrected for aircraft travel without wind and wind for the numerical sensitivity run. Level means Uncorrected, Additive means Bank + pitch and Horizon means Horizon Angle. The trial lens adjustment on page 7 is a separate experiment.

## Rebuild in a working copy

Use Python 3.12, requirements.txt, FFmpeg and DejaVu Sans regular and bold. Set FONT_DIR if needed. The scripts overwrite generated files. Check the original packet first.

    export OPENBLAS_NUM_THREADS=1
    python panorama/calculate.py
    curl -fLsS 'https://www.navair.navy.mil/foia/sites/g/files/jejdrs566/files/document/%5Bfilename%5D/3%20-%20GOFAST.mp4' > navy.mp4
    python panorama/mosaic.py navy.mp4
    python visuals.py
    python make.py
    python check.py

The Navy MP4 is external. The renderer requires SHA256 02ec3458ad40d9db1d5385291c3fba53bfa7cf68113335a58e602967784cd559. Skip the download and mosaic step to use the supplied plates. PDF and image bytes may vary with fonts, codecs or library versions. For the original experiment, separately unpack GoFast-Elevation-Results.zip and check its manifests before running controls.py, recover.py, evaluate.py and diagnostics.py in that order. The new calculation imports recover.py from that archive and starts from saved patch matches. The old guide covers the other experiments. Preserve each archive's own directory.

## Reading the files

Angles are degrees, left and down negative. Frame numbers are zero based. Frame 408 establishes the start. The next 93 possible updates are frames 413 through 965 in steps of six. The endpoint uses interpolation through 968. The 140 photographs per strip run from 408 through 964 in steps of four. Three shifts are interpolated. The gap flag belongs to the resulting point. The eight older keys use the original transcription.

In scores.csv, keyRMS compares the eight changes. elRMS and panRMS use all 93 estimated updates. outside is the RMS of max(0, absolute elevation error minus 0.5°). inside counts readings within that band. bias is mean signed elevation error. joint is a descriptive quadrature sum of coordinate errors, not an angular distance on the sphere. The paper reports each direction separately.

The renderer masks the target and much of the symbology, enhances local contrast and blends overlapping images at 256 pixels per degree. Direct views share an observer. For motion, the solver uses the spherical sea intercept at the old center. The renderer uses that depth to accumulate travel in local horizontal planes and projects onto a common starting grid. This approximation preserves the fitted center shifts to within 0.000001 pixel by construction. It supplies no independent check on the off-center geometry. Seams, repeat texture and gaps can survive. No wind plate is implied by the numerical comparison.

## Audit details for revision 6

* Figure 1 uses readings.csv from GoFast-Comparative-Rerun, frames 479–491. Figure 2 and the atlas use the PNG plates, footprints.csv and the endpoint fields of scores.csv. The atlas detail is centered at frame 700. Figure 3 uses paths.csv and samples.csv. Figure 4 plots elRMS across anchor for each rule shown. Run make.py for the paper and visuals.py for the atlas. Figure 5 uses GoFast-Timing-Transfer predictions.csv, model sync, phase test, elResidual. The combined timing score pools both axes.
* Tables 1 and 2 use scores.csv at anchor −27. Read keyRMS and elRMS for Table 1, elRMS and panRMS for Table 2. Compare the direct and moving paths against predictions.csv, case base. The verifier checks paths within 1e-9 degrees, the rederived nominal scores within 1e-8, and formatted table entries exactly. diagnostics.csv, mode raw, records 11 wins over Additive in 13 cases on the original keys.
* Page 6. Extract GoFast-Heading-Audit separately. Run python sweep.py there. For each rule select the minimum El in sweep.csv and read pan on the same row. The 1,440 headings are alternatives on a single recording. PV at 308.5° gives 1.83° and 2.25°. Level at 308.25° gives 0.62° and 2.87°. Tolerance 0.005°. At heading 235° the two analyses agree on the eight-key elevation scores. The earlier sweep uses interpolated azimuth. Its pan column cannot substitute for the 93-update bearing scores.
* Table 3. GoFast-Texture-Audit, study.py, pairs.csv. Filter smooth25_4, imported, quad, 0.7°, lens 0 or 4e-7, start ≥408 and end ≤965. Use RMS of observed minus predicted and square root of total heldoutSSE divided by total count. Check scores.csv primary at quad and 0.7° for all 16 matched settings. Table 4 uses Gimbal-Deck results.csv, rotation_deg and sweep_deg for fixed, flat2000, sphere2000 and recorded. See Earlier-audits.md for detailed commands, the Study 04 Gimbal comparison, timing and controls.
* [12] [AARO Go Fast methodology, Figure 10 and wind discussion](https://www.aaro.mil/Portals/136/PDFs/case_resolution_reports/AARO_GoFast_Case_Resolution_Card_Methodology_Final.pdf?ver=qXvjrruO_0MgtnTsfYnCEQ%3D%3D#page=17). The historical wind estimate is separate from the illustrative heading. Earlier-audits.md and Earlier-review.md document the underlying studies using their previous numbering.
