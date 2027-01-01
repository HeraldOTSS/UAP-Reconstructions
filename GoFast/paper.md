# Can a GoFast panorama recover elevation?
## Five ways to orient the same Navy infrared footage
> Starting at the displayed −27°, Horizon Angle recovered the elevation history best if we ignored aircraft travel. In our primary test, which included travel, Uncorrected came closest. All five ended too low. Projected vertical beat Bank + pitch in both tests.
Yannick Peings asked which way of stitching GoFast into a panorama best recovers the change in elevation shown in the video. Elevation here means where the camera points vertically. A change from −27° to −35° means it looks 8° farther down. We tested five ways of leveling the frames, then checked whether the same reconstructions also recovered the horizontal sweep.
The distinction matters for Gimbal. In that video a curved panorama has been used to infer a downward camera tilt. A small rotation of each sideways step can turn some of that motion into vertical travel. Mick West’s comparison and our earlier study both showed how strongly the apparent drop depends on the leveling rule. A separate recording gives us an opportunity to check the method. [1–5]
## What counts as up?
Imagine an arrow sticking up through the roof of the aircraft. It leans when the aircraft banks. Projected vertical (PV) measures the angle between that arrow and Earth’s vertical as seen in the camera view. Looking straight ahead with a level nose, we see the full bank. Looking horizontally at 90° to the nose, that same bank produces no image roll under PV.
Logicbear described this observer geometry and Mick West implemented it. PV uses bank, nose pitch and both viewing angles. West’s separate Horizon Angle formula omits explicit elevation and treats pitch differently. Zaine M. raised the question of applying such corrections to GoFast. [4, 5]
Bank alone applies the full bank. Bank + pitch adds a pitch correction that varies with the horizontal viewing angle. Uncorrected leaves the picture as recorded, with any native stabilization intact. Perspective can still turn the background.
## A close match that misses 43% of the sweep
In the direct stitch, PV recovered an 8.44° drop against the displayed 8°. But it recovered only 12.33° of an estimated 21.71° leftward sweep. The photographs on page 3 and the two angle histories on page 4 show how this happens.
# How we built the comparison
## Start where the camera is tracking
In GoFast the Navy aircraft’s infrared targeting camera (ATFLIR) looks steeply down toward the sea. After lock, the target stays near the center and the water pattern slides past it. We followed that pattern from frame 408, about 13.6 seconds into the video, to the last clear elevation change at frame 965. We left the fast acquisition pans out of the panorama. [3, 6]
We tracked small patches of water four frames apart. For each pair we estimated how far a patch at the center would have moved, allowing the rest of the image to stretch, turn and shear. All five rules used the same shifts. Each rule changes how much of a shift counts as horizontal and how much counts as vertical.
## Two ways of interpreting the same shift
A direct stitch treats the camera like a person turning in place. If the water moves upward in the leveled picture, the camera must have pointed farther down, provided the scene was stationary.
In flight the same patch can move in the picture simply because the aircraft has moved. For the second stitch we located the patch on a stationary spherical sea, moved the observer, then solved for the remaining change in pointing. This was the primary test selected before the original scores were calculated. We had already seen the footage and display readings.
We started at −27°. PV used its own estimate of elevation at each step. No rule used later elevation digits to steer the stitch. We supplied bank and azimuth (the angle left or right of the nose). A bird could change course, so we imposed no target path.
## What the display can tell us
!sample
~Figure 1. Elevation digits in GoFast. Green marks possible updates six frames apart. A repeated digit can reflect a fresh sample. A change to −28° need not mean the sightline has reached exactly −28°.
Across the recording, all 23 azimuth changes and 13 unambiguous elevation changes fell at the same point in a six-frame cycle. That suggests about five updates per second. It leaves the age of the information unknown. We score eight digit changes and, separately, 93 possible updates including repeats. [6, 9]
# Ten panoramas from the same water
Read from green to orange. The strip locates the water from the starting viewpoint. The numbers give the camera direction at the end. Compare them with −35° elevation and an estimated 21.71° left.
!grid
~Figure 2. Navy GOFAST, common scale. At right the aircraft sees the last patch from a new position, so its angle differs from the orange dot’s position. We calculated the angles from the shifts used to place the images. Photos end at frame 964. Angles at 965 interpolate between 964 and 968. See the atlas for enlargements.
# How much of the leftward sweep do we recover?
The display moved 12° left relative to the nose. We added 9.71° of estimated aircraft turn to get a 21.71° leftward sweep relative to the starting direction. We estimated the turn from bank and airspeed.
!compare
~Figure 3. Video frame runs left to right. Dots show displayed elevation or displayed azimuth change plus the estimated turn. Beige bands mark intervals with missing shifts. Three rules are shown for clarity. The atlas plots all five against the same references.
## What changes when the aircraft moves?
In the direct stitch, PV closely follows the downward trend while missing much of the left turn. When we include aircraft travel, the left turn grows from 12.33° to 26.30°. That gets us closer horizontally, but the reconstructed drop grows from 8.44° to 13.39°.
The stitch uses azimuth and bank too. The horizontal comparison checks consistency with those inputs. Our earlier check interpolated azimuth to 57.5° left at frame 965, giving 22.21° instead of 21.71°. Neither estimate comes close to the direct stitch. We lack independent heading telemetry.
> Horizon Angle, the closest direct elevation match (page 5), recovers only 12.44° of the estimated 21.71° leftward sweep.
# Which rule recovers elevation best?
## Eight changes versus the full display history
A digit may switch to −28° near −27.5°. Scoring only at switches can favor a path that runs half a degree too low between them. The 93-update score covers frames 413–965, including times when the digit held steady.
|Orientation rule|Direct 8|Direct 93|Motion 8|Motion 93|
|Horizon Angle|0.134°|0.558°|3.105°|3.151°|
|Projected vertical|0.197°|0.613°|3.212°|3.242°|
|Bank alone|0.236°|0.593°|3.180°|3.200°|
|Bank + pitch|0.510°|0.848°|3.532°|3.511°|
|Uncorrected|0.982°|0.623°|1.943°|2.158°|
~Table 1. Root mean square (RMS) elevation error against the displayed numbers. Smaller is better. Larger misses count more. All four columns use a −27° start. Motion includes aircraft travel with no wind.
Over 93 updates, Bank alone also edges PV. PV’s direct lead over Uncorrected falls from 0.785° to 0.010°. Counting misses within ±0.5° as zero and only excess beyond that band gives 0.203° for Horizon Angle, 0.248° for PV and 0.282° for Uncorrected. With motion, even Uncorrected misses by 1.720° on that measure.
## What if −27° was rounded?
!anchor
~Figure 4. Starting elevation versus RMS error over 93 updates. Vertical scales differ. We tested 21 starts within the rounding limits of −27°. Bank alone is in Table 1 and the audit.
Across these starts Horizon Angle led the direct stitch 12 times and Uncorrected nine. Uncorrected led all 21 with motion. PV beat Bank + pitch at every start in both tests. These are sensitivity checks on one recording.
# Can wind reconcile the two directions?
## A common aircraft path for all five rules
We added AARO’s historical wind estimate at 25,000 ft, 101 knots from 255°. We chose 235° as an illustrative starting heading after exploring headings on this footage. Wind changes the aircraft’s ground travel. We still held the water pattern fixed. [6, 7, 12]
|Orientation rule|Direct|Motion|Motion and wind|
|Horizon Angle|0.558 / 4.735|3.151 / 2.734|2.788 / 0.464|
|Projected vertical|0.613 / 4.794|3.242 / 2.674|2.875 / 0.450|
|Bank alone|0.593 / 4.807|3.200 / 2.664|2.838 / 0.483|
|Bank + pitch|0.848 / 5.066|3.511 / 2.462|3.145 / 0.489|
|Uncorrected|0.623 / 4.074|2.158 / 3.236|1.806 / 0.838|
~Table 2. Each cell gives elevation error first and bearing error second, both RMS in degrees over 93 updates. All use the same −27° start. Compare the first numbers with one another, then the second numbers.
## The horizontal discrepancy largely disappears
With wind, PV ends 21.54° left against a reference of 21.71°. It also follows the horizontal history within 0.45° RMS. Yet its inferred elevation ends at −39.79°, almost five degrees below the displayed −35°. This example tests sensitivity to wind. It cannot confirm the heading.
Uncorrected again leads on elevation. It finishes at −37.60°, still 2.60° too low. Even starting at the upper edge of the rounding interval leaves 1.30° RMS elevation error with this rule.
## Would a different heading fix it?
An earlier check tried 1,440 starting headings per rule at 0.25° intervals, using the eight original checkpoints and interpolated azimuth. Even choosing the heading that minimized PV’s elevation error left 1.83° RMS vertically and 2.25° horizontally. Uncorrected reached 0.62° vertically at its own best elevation fit, but missed by 2.87° horizontally. [7]
The field of view, aircraft height, bank, display reference and water motion also affect the split between travel and pointing. Small errors can accumulate.
> No tested rule establishes a reliable pointing history in both directions.
# Can we predict how the picture twists?
## Let each pair of frames shift freely
Here we supplied smoothed azimuth and elevation from the display. Each pair of frames could slide freely in both directions over a flat sea. We then compared the predicted twist of the water pattern with the measured twist, allowing for stretch and shear. This test cannot validate elevation recovery. [8]
|Orientation rule|Turn error|Patch error|Trial turn error|
|Horizon Angle|0.2457°|2.4532 px|0.2672°|
|Projected vertical|0.2480°|2.4557 px|0.2711°|
|Uncorrected|0.2637°|2.4432 px|0.2613°|
|Bank alone|0.2860°|2.4785 px|0.3173°|
|Bank + pitch|0.2883°|2.4843 px|0.3213°|
~Table 3. RMS turn error per four-frame step and RMS position error on patches left out of the shift fit. The trial applies an uncalibrated lens correction to every rule. This separate fit used 27,378 patch matches over 136 accepted steps through frame 964, excluding gaps.
PV reduced turn error by 14% against Bank + pitch, but improved patch error by only 1.2%. Uncorrected best predicted the withheld patch positions in the recorded image. Across 16 combinations of tracking, bank and lens settings, Horizon Angle beat PV and PV beat Bank + pitch on both measures every time. The small gaps share the same footage.
## A counterexample at the end
Between frames 460 and 588, the pattern turned 11.13° clockwise. PV predicted 13.83° and Uncorrected only 3.18°. Over frames 948–1028, extending beyond the panorama test, the water turned 3.46°. PV predicted 6.49° and Uncorrected 3.48°. The near match in total still missed the timing of the final jump.
The trial lens correction changed the estimated total turn over the primary steps from 25.72° to 13.33°. With that correction Uncorrected also led on turn error. Predicting zero texture turn at every step gave 0.2708° RMS in the trial, virtually tied with PV. Uncorrected still includes perspective effects.
> PV’s relative advantage over Bank + pitch survives. A rule can follow the changing orientation better while still placing the entire water pattern in the wrong position.
# Could the display be out of time?
## A small residual that required a large adjustment
Could a single flight explain the water shifts? Here we fitted a continuous pointing path to the display and water together. We used the same wind, a starting heading of 234.96° and viewing angles within the inferred rounding limits. With synchronous readings, the largest PV miss along either image axis was 21.40 pixels. A constant roll adjustment of 13.87° reduced that to 7.44 pixels. [9]
A search found a peak miss of only 0.95 pixels by allowing 20.54° of extra roll, rounding elevation down and having the digits appear 24 frames before the corresponding image. That would be a lead of about 0.8 seconds. We checked whether it worked elsewhere.
## A check during acquisition
Two rapid sweeps before lock moved the azimuth display from 37° to 39° left and from 39° to 41° left. Even the nearest edges of the respective one-degree intervals require a degree of leftward change. That lead and roll adjustment gave 0.21° left and 0.02° right. The lead fails here. Fast panning or different processing after lock could affect this check. [10]
## Does elevation have its own delay?
We fitted timing, roll and angle biases during acquisition, then froze them. Using subsequent water motion and bank, we predicted the later digits. Across both axes the RMS error beyond the rounding intervals was 0.530° with synchronized readings, 0.606° with a shared fitted shift and 0.579° with separate shifts. [10]
!lag
~Figure 5. A separate reconstruction using PV and synchronized readings. Predicted minus displayed elevation after lock. Digit changes cause the jumps. Below the green ±0.5° band, the model points too far down. This series uses a different starting frame and fit from Figure 3.
> An elevation discrepancy persists. We found no reliable timing adjustment to carry over to Gimbal.
# What carries over to Gimbal?
## Check the whole sweep
A reconstruction that gets the elevation change right can still miss the horizontal sweep. Both directions should be reported together, including for our own Gimbal panorama. When possible, compare against data that were withheld from the reconstruction.
In Gimbal, using the same 103 cloud shifts, PV put the endpoint 0.025° below the start and Bank + pitch put it 0.358° below. PV also predicted withheld cloud positions slightly better, with 1.543 versus 1.579 pixels RMS. The smaller drop is a property of that construction. Establishing camera motion requires a separate check. [1]
## Background turning can come from translation
Nearby patches move farther across a picture than distant ones. An estimator that fits one rotation to the entire picture can mistake part of that difference for turning. We tested the effect by prescribing PV and tracking patches on a simulated cloud deck 2 km below the camera. [11]
|Gimbal comparison|Turn recovered|Endpoint distance|
|Camera turns in place|13.80°|3.86°|
|Moving camera, flat deck|27.94°|1.11°|
|Moving camera, spherical deck|30.40°|1.47°|
|Recorded clouds|30.41°|3.47°|
~Table 4. Simulations in the first three rows. The last row uses measured cloud positions. Endpoint distance measures the angle between the first and last image centers. Turn measures the accumulated twist of the scene. The assumed cloud depth is illustrative.
The spherical case almost exactly matched the recorded total turn, yet covered less than half the distance between endpoints. PV was an input to that simulation. The result illustrates a possible bias in estimating rotation from a moving observer. It cannot identify the real cloud depth or explain GoFast’s elevation discrepancy.
## Answer to the panorama challenge
> Horizon Angle led the direct elevation comparison at our nominal start. Uncorrected led once we modeled aircraft travel. PV consistently beat Bank + pitch in the main comparisons, but did not recover a reliable elevation history from the moving aircraft. A close match in one dimension cannot validate the panorama.
# Evidence and reproducibility
## How to read the comparison
The Navy recording runs at about 29.97 frames per second. Our reference geometry uses 0.700° across 426 pixels, a 25,000 ft aircraft at 369 knots true airspeed, a coordinated turn from the Sitrec bank series and pitch of 3.6° divided by the cosine of bank. We treated azimuth and elevation as relative to level axes aligned with aircraft heading. The footage cannot establish those conventions.
For the original score, 27,535 patch matches contributed to 137 measured four-frame steps through the step containing frame 965. We interpolated three missing shifts beginning at 632, 636 and 780. The first tabulated change after the start is at frame 486 in the old keys and 485 in the new transcription. The two score sets preserve that difference. No later elevation was fitted. Bearing uses shared bank and azimuth inputs. Neither the updates nor the alternative settings are independent trials.
The 93-update scores, the starting-angle sweep, the wind comparison and the photographs are retrospective. The original plan designated the moving-camera, no-wind case as the primary test. PV beat Bank + pitch in 11 of 13 earlier direct sensitivity runs. Bank + pitch won the original direct comparison at a −26.5° start or with a 0.65° field width. The 93-update test changes that first result. See the audit guide for the original cases.
## Sources and audit guide
[1] UAP Reconstructions, Which way is up in Gimbal? Study 04 v1.1, Tables 1 and 3. [2] Y. Peings and M. von Rennenkampff, arXiv 2306.08773v2, PDF p. 8. Their 2023 elevation model rises from −2° to −1.95°. The panorama question was relayed separately to this project.
[3] NAVAIR, GOFAST and GIMBAL recordings. [4] Logicbear, West and Zaine M., Metabunk posts 276183, 276284, 276445 and 358429. [5] West, Sitrec2 JetUtils.js (8479a95) and Gimbal-Analysis (9ec6892), cloud survey and leveling comparison. Our rule labels specify tested implementations without assigning a formula to Peings.
[6] GoFast Elevation Results and Clean Audit. [7] Heading Audit. [8] Texture Audit. [9] Display, Coordinate and Comparative Rerun audits. [10] Acquisition and Timing Transfer. [11] Gimbal Free Clouds and Deck. [12] AARO, Go Fast methodology, Fig. 10 and accompanying wind discussion. The audit guide links the sources and code.
~The project owner directed the questions and challenged assumptions. ChatGPT performed the calculations and drafting, generated the graphics and conducted the internal reader reviews. No external peer review is implied.
