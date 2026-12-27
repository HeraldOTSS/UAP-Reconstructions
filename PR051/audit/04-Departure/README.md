# PR051 | Predicting the departure with constant object velocity

The ground-intercept track predicts a large rightward streak without assigning acceleration to the object. The long model gets the direction approximately right but overshoots, broadens the streak too much and loses it early. The short model misses to the left and stays visible too long. Both miss individual widths. This is a retrospective, conditional reconstruction. The event has already been examined and some geometry choices come from that work. The calculation does not use any final streak position, speed, width or exit time to set its parameters. It uses contemporaneous HUD values, including updates beyond each image center during modeled integration.

## Run in the extracted folder

    python -m pip install numpy matplotlib
    python predict.py
    python controls.py
    python chart.py

For optional re-extraction install FFmpeg on PATH, then run

    python -m pip install scipy opencv-python-headless
    python verify_images.py

That script downloads two videos (about 247 MB) if missing, checks SHA-256, remeasures pre-event registration and compact centers and checks calibration and final positions and widths. Tested with OpenCV 5.1.0. Decoder and library changes may affect results. It cannot verify manual readings, the assumed timing or source authenticity. Public release mirror https://realufo.org/doc/DOW-UAP-PR051 . West combined clip discussion https://www.metabunk.org/threads/pr051-syria-uap-2021-apparent-instantaneous-acceleration.14733/page-2 . Exact file URLs and digests are in verify_images.py.

## Inputs and indexing

The ground intercept is the estimated terrain intersection of the center line of sight. sheet.txt is the user's manual transcription. West index = sheet + 1 in the event window. HUD-review.png shows the West mode, coordinates and C/S. control.csv adds four earlier coordinate pairs and ten compact image centers. The six pre-event background registrations in registration.csv map resized West coordinates into the 1280 by 720 public view. Their median is extrapolated to earlier anchors. Same incident, different edits. No final target pixels are needed for this transform.

West 1206–1210 are compared with public 8555–8559, skipping the near-repeat 8560 before mapping West 1211–1213 to public 8561–8563. edge.png shows successive right-side crops labeled by public index. Faint residual streak through 8562, no clear trace by 8563. Visibility is a visual judgment. Comparison uses the final frame with any model sample in view through 8563. Visible at 8563 means the exit is unresolved or later. A single-frame timing difference is weak evidence here.

## Forward calculation

The primary model uses compact centers at West 1157 and 1204. The short model uses 1199 and 1204. The all model fits least squares velocity across all ten estimated 3D points with the final anchor fixed. West 1204 is the last compact anchor. Image coordinates are converted to sightlines assuming a 59 m field at 22.62 NM, 41.55 km ground range, 14 degree bearing, 4:3 stretched to 1280 by 720, flat terrain and no roll. Linearly interpolate the HUD coordinates. Assume platform velocity (-59,-14,0) m/s east, north, up and acceleration (0,-2,0) m/s² from the earlier reconstruction. Set the object at a trial 10 km slant range at 1204 and use a 25 m/s opening rate to assign earlier ranges. The computed world velocity remains fixed. No range or object identity is established.

Calibration.csv (lowercase filename) contains the two earlier passes at public 5588–5596 and 5654–5662. The median of width divided by 0.9 times absolute image speed gives 73.57 ms. This effective duration includes source size and processing. Sample 601 equally weighted positions across this window at 29.97 West frames/s. Clip to the image, compute mean visible x and y, and subtract horizontal 5th from 95th percentile. The real measurements in observed.csv use vertically filtered excess contrast above 16, selected crops and a 90% width. Differences in response, noise, finite source width, clipping and image processing can change the comparison. Predictions do not include a detector threshold or an explicit simulation of display capture.

## Read the results

- predictions.csv contains visible and full centers. scores.csv compares the first five visible streak frames. Position error averages 2D distances and width error averages absolute differences. Positive y is down. Direction uses mean centers in the first and fifth frames. The modeled full motion is 595 px right in the long run. Clipping reduces the visible-center change to 535 px. The measured change is 494 px. Predicted median width 276 px versus 226 measured. An earlier half-frame sample improves mean position error from 54 to 26 px but worsens width error from 47 to 59 px. This is sensitivity, not an independently established alignment.
- precheck.csv tests the compact positions. Long-baseline interior errors reach 179 px. Short-baseline errors before 1199 are backward extrapolation. These limitations preclude a precise claim of constant object velocity.
- components.csv keeps the trajectory fixed and replaces either or both post-1204 ground coordinates with a continuation at their earlier average rates. E means only easting follows the actual updates. N means only northing does. Compare visible centers at 1206 and 1210. Image axes mix grid components. The partial runs are separate experiments, not additive fractions.
- stress.csv uses 250 draws per test for both baselines. Perturb spreadsheet entries independently by integers from -2 through +2 or replace each units digit at random. These are challenges, not confidence intervals. The second test also alters clear digits. Missing values indicate a frame with no visible model sample. The four sparse earlier readings are fixed. Neither test represents correlated timing or transcription errors.

No likelihood comparison between physical acceleration and camera motion is implied. A better independent record of pointing and frame timing would make this test more discriminating.
