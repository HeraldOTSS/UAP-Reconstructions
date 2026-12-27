# PR051 · Does the 2021 Syria video require instantaneous acceleration?

[Read the paper](PR051-Paper.pdf) · [Watch the 65-second reconstruction](PR051-Reconstruction.mp4?raw=true) · [Browse the audit](audit/) · [Download repository ZIP](https://github.com/HeraldOTSS/UAP-Reconstructions/archive/refs/heads/main.zip)

The purpose of this test was not to arrive at precise modeling, but simply to explore the timing of the blur with the change in sensor behavior and model how that might appear on video.  The pursuit of a more complete model was not attempted because we determined that ambiguities in the recording chain and file history left too many variables in question. The recorded streak moves 494 pixels right in about 0.13 seconds. Two simulations keep the object moving at constant velocity while changing the camera’s aim. They produce shifts of 535 and 515 pixels. The camera can produce a rapid apparent departure, but for this effort the object's precise rate/acceleration remains unresolved.

## Check the results

Extract the repository ZIP or clone the repository. Open a terminal in `PR051/audit`, alongside the study’s `verify.py`, and run

```sh
python -m pip install numpy scipy
python verify.py
```

The verifier checks file integrity, reruns the main models in a temporary directory, compares 12 tables and checks the paper’s headline measurements. It uses archived inputs. The last line should read `Headline comparisons verified`.

The [audit README](audit/README.md) maps figures and tables to the underlying data and describes optional re-extraction from the videos. The 47-second demonstration inside the audit is an input to the updated video linked above.

The study uses the public release and Mick West’s Combined Clip B. AI assistance was used for analysis, code, writing and video production. Third-party materials retain their own reuse terms.

[Official release and description](https://www.dvidshub.net/video/1007707/dow-uap-pr051-syrian-uap-instant-acceleration) · [Repository home](../)
