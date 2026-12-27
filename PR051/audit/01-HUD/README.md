# PR051 | Departure and HUD audit

## What the sources allow

Use West's combined clip to read the HUD. Use the long public release to inspect the streak. Neither file is an authenticated stream of sensor exposures. These are two presentations of the same event. They cannot establish object identity, range, physical acceleration or exposure time.

* Mick West, Syria Combined Clip B, 1920 × 1080, 30000/1001 fps. Edited Corbell material. Source discussion and link in post 59 at https://www.metabunk.org/threads/pr051-syria-uap-2021-apparent-instantaneous-acceleration.14733/page-2
* DOW-UAP-PR051, 1280 × 720, 30 fps. RealUFO mirror at https://realufo.org/doc/DOW-UAP-PR051 . The government release covers the coordinate and tracking fields. The later occurrence at 285 seconds shows the departure. The hashes in extract.py identify the downloads, without authenticating their history.

## Reproduce

Unpack into an empty directory. From that directory run the following with FFmpeg on PATH and Python installed.

    python -m pip install numpy Pillow
    python extract.py

The script downloads about 247 MB unless west.mov and public.mp4 are present, checks SHA-256, decodes from frame zero and overwrites generated PNGs and CSVs. Tested with FFmpeg 7.1.6, NumPy 2.3.5 and Pillow 13.0.0. Timestamps use nominal constant frame rates from zero. Minor grayscale differences may occur with different decoders.

## Read the evidence

HUD.png contains native-size grayscale crops. The first number is the zero-based movie frame. The upper coordinate is easting. West-motion.png and Public-motion.png are native-size strips from each source using that source's own frame count.

readings.txt contains manual candidate readings from the crops. A question mark is an unresolved digit. Even digits given as numbers are provisional, especially in the blended transition. The analyst had seen the supplied screenshot. This is a visual recheck, not blind OCR. The script reproduces the crops and calculations, not the human judgments. For a blind check, give HUD.png alone to a new reader, archive their readings and compare. sheet.txt records the screenshot separately. PR051-HUD.csv joins them using movie frame = sheet frame + 1 in the 17-row overlap. RATE first appears at 1202, G is faint at 1207 and clear at 1208. Compare also 1212 showing 12185 / 93017. Sheet labels outside the overlap are extrapolated. No fixed public-to-West offset is assumed.

rates.csv uses sheet indices. Endpoint rates divide net easting change by elapsed frame intervals. OLS uses all screenshot values in each window. Bounds replace each endpoint's ones digit with any digit from zero through nine, holding the higher digits in readings.txt fixed. These are worst-case endpoint ranges, not confidence intervals or bounds on OLS. For example, 12130–12139 to 12160–12169 over five steps gives 21/5 through 39/5. Then 12160–12169 to 12170–12179 over six gives 1/6 through 19/6. Including the step to 12185 raises the nominal second rate. A tens-digit error, mixed frames, readout lag, or different window could change the result. The displayed ground coordinates cannot be equated directly with sensor angles or object motion in the image.

## Streak check

public.csv includes frame-to-frame mean absolute grayscale change over the whole picture. Frames 8559 and 8560 differ by only 0.0058 levels on average. Avoid assigning two independent positions there. The streak is conspicuous in 8555–8561 and appears farther right and lower later in that interval. West 1204–1205 show a short extension and 1206 a clearer separated trace. Precise onset depends on the criterion.

streak.py searches for bright horizontal segments in a band around the departure. Each score is the largest mean brightness above the average of rows three pixels above and below, at widths 20, 32 and 48. Coordinates are window centers in full image pixels, origin top left. Search bounds and exclusions are in the code. Peaks can jump between parts of a streak or unrelated edges, as at 8549–8550. They are diagnostic markers only. Do not fit object speed to them. To test constant motion, first recover local background motion, establish image orientation and scale, and model timing and processing of the streak including repeated frames.
