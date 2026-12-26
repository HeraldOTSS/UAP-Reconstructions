# Does the curve in the Gimbal video prove the object was nearby?

**Plain-language paper · Draft 2 · 25 December 2026**

[Read the four-page PDF](audit/papers/Gimbal-Range-Argument.pdf) · [Word edition](Gimbal-Range-Argument.docx) · [Download the audit ZIP](Gimbal-Range-Audit.zip?raw=true) · [Browse the evidence](audit/README.md)

A distant aircraft flying straight and level can produce nearly the same curve as the video panorama. Even if the curve measures camera tilt exactly, the simple explanation that the fighter closed on a source at a fixed height below it gets the timing wrong.

## What happens at 20 seconds?

![The panorama has dropped 0.353 degrees while the fixed-height calculation predicts a rise of 0.013 degrees.](audit/figures/timing.png)

At frame 600 the modeled range is 8.05 nautical miles, still slightly greater than the starting 8.00. The panorama has already made 98% of its net drop. This tests closing at a fixed height difference. The published close-range reconstruction allows a climb.

## Explore the three tests

Extract the ZIP and open **START.html** in a browser. Select a test and drag the slider to compare the values at any sampled frame. The viewer runs offline. The ZIP also contains the paper and both supporting technical studies.

| Figure | Question | Evidence |
|---|---|---|
| [1 · Leveling](audit/figures/levels.png) | How much does the curve depend on the choice of vertical? | [Three leveling rules](audit/data/navy_levels.csv) |
| [2 · Distant flight](audit/figures/jet.png) | Can a distant aircraft reproduce the drop? | [West’s fitted model and video panorama](audit/data/tilt-jet.csv) |
| [3 · Timing](audit/figures/timing.png) | Does the nearby prediction follow the curve through time? | [Range and tilt series](audit/data/tilt.csv) |

For calculations and limitations, see the [audit guide](audit/README.md) and [verification log](audit/results.txt). The comparison of flight paths includes all [four cases favoring reversal](audit/data/survey-pairs.csv). The analysis uses the same recording as [Kinematics](../01-Kinematics/) and [Optical rotation](../02-Optical-Rotation/). It supplies no independent radar measurement.
