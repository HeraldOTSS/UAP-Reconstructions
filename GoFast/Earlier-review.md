> Historical notes only. All page and table numbers below refer to the earlier r4 draft. Use README.md for this edition.

# Review record • Study 04 companion, revision 4

**Ready for review as a comparative methods paper.** Two simulated readings for a general reader familiar with the videos. No independent panel or external peer review. This private candidate preserves revision 3 separately. It adds an explicit scale check, a new timing figure and a matched elevation control. It makes no claim to a unique flight path or a calibrated instrument.

## First reading • revision 3

| Location | Likely reader interpretation and problem | Change |
|---|---|---|
| Page 1 | PV projects an Earth-up arrow. That description misses the aircraft reference and gives no reason for looking sideways to matter. | Start with the aircraft-up arrow relative to Earth vertical. Give the sideways example and name the predecessors. |
| Page 2, Table 1 | The smaller stitched drop proves the camera stayed level. | Credit the preceding cloud comparison. Separate the endpoint from the prediction of withheld patches. |
| Page 3, Table 2 | A large error proves the target turned. | Explain the assumed target path and what would change if the target were a bird. Keep the poor absolute score. |
| Page 4, Table 3 | Uncorrected predicts no turn. A 14% gain must be large in physical terms. | Compare with an explicit zero-turn prediction. In the trial coordinates PV effectively ties zero. Report the patch difference separately. |
| Page 5, Figure 1 | Two nearly identical totals imply good timing. | State that the control misses the last jump. Use a shared degree scale, separate frame labels and direct endpoint values. Keep the unfavorable late interval. |
| Page 6, Figure 2 | The highlighted frames are known sensor sample times. The 81.6 m value measures an actual flight error. | Call the frames possible display updates and explicitly withdraw the bound as a limit on the flight. |
| Pages 7–8, Tables 4–5 | A subpixel center fit verifies the flight. | Separate the fitted peak from patch RMS and retain both acquisition failures using the fitted roll. |
| Page 9, Table 6 | A single timing shift explains the elevation discrepancy. | Add Figure 3 showing signed errors throughout the withheld segment. It tests a different path from the early feasibility plot. |
| Page 10, Table 7 | The 30.40° simulation establishes PV. | Emphasize the missed distance between endpoints, simulation inputs and the moving-water limitation. |
| Page 11, Table 8 and onset discussion | Half the trials changed the initial elevation and tilt together. Counts alone hide the scale of the miss. | Add 50 steady −1.8° controls. Pair by start level, rule, gap and relative motion. Report the median change for each onset in Table 9. |
| Page 12 | Labels might be mistaken for formulas used by Peings and von Rennenkampff. | Cite their actual elevation assumption and the versioned implementations separately. |

## Second reading • revision 4

The question is whether a rule that helps align Gimbal clouds also predicts how the sea pattern turns in GoFast. The strongest result is the repeated advantage of both geometric formulas over full bank plus a pitch term. The strongest counterargument is Uncorrected’s better water-patch prediction, especially given how much the lens trial changes the angular comparison. These experiments leave the absolute orientation and timing of the recorded display unresolved.

**Resolved.** The opening explains what is projected. The free shift, common flight and withheld display tests have distinct questions. Figure 1 shows changing performance across windows. Figure 2 separates observed digits from hypothesized sampling. Figure 3 makes the increasingly negative discrepancy visible. Table 9 makes the loss from the late declines measurable. The same three late onsets worsen every tested fit under both baselines.

**Newly found and corrected.** Table 3 headings were crowded. Shortened them and redistributed column space. Figure 3 could look like a succession of physical jumps. Its caption now identifies the changing digit. Table 9 names the two orientation rules and identifies the starting elevations. The sea simulation limits are now stated alongside the cloud example. Rendered pages and revised graphics were inspected again.

**Persistent limits.** The zero-turn and matched-control checks were added after seeing results. They clarify interpretation and supply no new replication. The image reference, bank, lens mapping, actual water motion and heading remain uncertain. A late decline of fixed size necessarily gets steeper when delayed. Table 9 tests those specific ramps, without isolating onset from rate. Measurement errors and fits are correlated. No error threshold here measures absolute sensor accuracy.

## Source and contribution record

The numbers in brackets refer to the paper and the exact links in README.md. This was a targeted source review. No first-discovery claim or claim of exhaustiveness follows.

| Item | Predecessor or input | Scope of reuse or change |
|---|---|---|
| Gimbal elevation context [2] | [Peings and von Rennenkampff, v2, PDF page 8](https://arxiv.org/pdf/2306.08773v2#page=8) | They use the continued visibility of the cloud line under a flat-cover assumption to constrain elevation and adopt a slight increase. The 0.4° decline here is a separate sensitivity test. |
| Imagery [3] | NAVAIR and [Gimbal release record](https://www.dvidshub.net/video/956955/gimbal-uap) | Same footage throughout. Hashes in README.md. The project reuses measurements and previously extracted display sequences. |
| Geometry [4,5] | Logicbear and Mick West, August 2022 discussion linked in the guide. [JetUtils.js lines 21–29](https://github.com/MickWest/sitrec2/blob/8479a95c884e5ca540dddf3636c65400e4d16377/src/JetUtils.js#L21-L29) and [lines 58–104](https://github.com/MickWest/sitrec2/blob/8479a95c884e5ca540dddf3636c65400e4d16377/src/JetUtils.js#L58-L104) | Checked the pinned code through GitHub. Horizon Angle corresponds to horizonAngle. PV is the aircraft-up observer geometry of getHumanHorizonFromPitchRollAzEl with local sign conventions. Neither determines the pod software. |
| Transfer question and comparison [4,5] | [Zaine M., November 2025](https://www.metabunk.org/threads/some-refinements-to-the-gimbal-sim.12590/#post-358429), [West’s formula comparison](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Studies/Katana/docs/CloudStreaks.md#which-formula-is-which) and [provenance](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Studies/Katana/PROVENANCE.md#L29-L35) | The elevation question and smaller apparent drop have clear antecedents. Bank + pitch here applies full bank plus the azimuth-dependent term. The separate Sin Cos approximation is not that rule. West’s 428-pixel scale and specific steps differ from Study 04. |
| Table 1, Figures 1–2 and Tables 2–8 | Study 04 [1], [survey sources](https://github.com/MickWest/Gimbal-Analysis/blob/9ec689208a734d434c8cc8e9e39e4c5a96fad058/Studies/Reconstruction/survey/SOURCES.md), Sitrec and [6–13] | Reproduced Table 1. Reused the survey cloud matches, display inputs and the project’s earlier calculations, figures and simulations. The changed late total uses a different estimator. The archive identifies the exact scripts. |
| Figure 3, Table 9 and zero-turn scale | Timing Transfer, Gimbal Elevation and GoFast Texture archives | New presentation of saved residuals, additional fixed baseline using the same solver, and a descriptive RMS calculation. Retrospective additions. |
   
The pinned Sitrec2 file unavailable through the earlier raw link was read through GitHub during this review. AARO’s ancillary threshold reference in the display audit could not be reopened through its direct PDF URL in this pass. It supplies no calibration or headline number. Historical project references retain their own attribution and terms. The owner directed the research questions and challenged assumptions. ChatGPT performed the calculations and drafting and conducted both internal readings.

## Audit coverage

The numerical checks started from extracted data. Study 04 checked 58 entries. The GoFast step table was regenerated from match files, with identical pairs.csv. The four-rule replay checked saved angle constraints and center errors and rescored all 792 paths from the patch data. The timing transfer verifier checked the split, projections and scores. The drift comparison, free-cloud fit, spherical deck and horizontal timing calculations were replayed. The synthetic render recovered 30.1555° and 1.4756° endpoint distance. The previous acquisition and perturbation checks are also retained.

The outer verifier checks file hashes, ZIP integrity, sampled headline values, the two timing conventions, figure inputs and the paired comparisons. A fresh PDF build checks the publication path. This review did not regenerate all source matches from Navy video, repeat the full parameter search, reconstruct the original weather data, test every third-party link or rerun every exploratory branch. No external publication was made.
