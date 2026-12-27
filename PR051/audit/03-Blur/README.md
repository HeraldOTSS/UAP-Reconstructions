# PR051 | Predicting final streak width from earlier passes

The earlier passes predict an approximate scale for the final streak. The predicted 90% width is 245 px, compared with a measured median of 226 px. Changes within the final pass and internal brightness peaks are less well explained. All three events were examined before designing this test. Only the two earlier passes set the blur parameter. This is a retrospective check, conditional on measured image motion.

## Reproduce

Install Python, FFmpeg on PATH, and numpy scipy matplotlib via pip. Run python model.py in this directory. The script downloads the public video from the URL in the code if absent, verifies the source digest and extracts gray frames. Source description https://realufo.org/doc/DOW-UAP-PR051 . The public video is an edited recording. Indices start at zero. Time uses 30 playback frames per second. The source video is excluded from the archive. checks.txt records output digests on this system. Library, decoder and rendering changes can affect exact digests.

## Procedure

Use the frame selections, coordinates and contrast procedure of PR051-Control-Audit. Subtract vertical Gaussian smoothing (sigma 17 px), subtract the cutoff, floor at zero, mask selected HUD pixels and sum vertically. Normalize each horizontal profile to area one. Measure the 5th to 95th percentile span and horizontal center before recentering. Use the first and last centers of each pass to get mean signed image velocity. Groups 0 and 1 are the early right and left passes. Group 2 is the final rightward pass.

For uniform motion of an unresolved point during a rectangular time window T, the horizontal light distribution is a box of length |v|T. Its middle 90% spans 0.9|v|T. Estimate T by taking the median of width/(0.9|v|) across the ten earlier samples. Thus 66.2 ms for the middle 90% gives 73.6 ms for an ideal full box. These parameters combine source size, time sampling, optics and processing. They cannot establish sensor integration time. The brightness profile is thresholded image contrast, not calibrated light.

For the final five frames use the final mean image speed with that earlier T. The local variant retains T and substitutes central differences of adjacent measured centers, with one-sided differences at endpoints. The final speed and position inputs are measured in the same imagery as width. The test does not predict speed, exit time, camera motion, acceleration, range, or identity. Frame 8555 could be transitional. We keep it in the test. The windows are selected by hand and adjoining frames are dependent.

## Reading the outputs

- frames.csv gives main inputs and predictions for cutoff 16 and original search half-widths 70 early and 155 late. local.csv gives the local variant.
- summary.csv contains four cutoffs and three horizontal padding choices per side. Training subsets are indicated by group numbers. The shared_box_ms field records the fitted box parameter for reference on all rows. Only the shared model uses it. The template stretches each earlier centered profile by the signed speed ratio, mirrors the leftward pass, then averages. The one_frame control assumes a point and 1/30 s uniform response. The constant_width control uses the median earlier span regardless of speed. Control widths use discrete quantiles. The shared model uses the analytic width.
- profiles.csv contains the five centered final profiles and four predictions. Overlap sums the smaller of the observed and predicted normalized signals in each pixel. One means identical, zero means disjoint. Mean overlap averages individual scores. Pooled overlap compares the averaged observed profile to prediction. Chart smoothing of measured profiles (sigma 3 px) is for display only.
- Original windows and cutoffs 10, 16, 22 and 28 yield shared widths 264, 245, 217 and 199 px versus observed medians 235, 226, 222 and 217 px. With 40 px extra per side at cutoff 16, prediction rises to 319 vs 271 px. Wider windows admit additional background, narrow ones can truncate tails. These tests are sensitivities, not confidence intervals. The model omits changing scene contrast, finite object width, perspective differences, clipping, and temporal blending. It cannot distinguish re-recording from other causes.
