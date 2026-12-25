"""Run both studies' saved-data checks from any directory."""
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise SystemExit("Run with Python assertions enabled.")

root = Path(__file__).resolve().parent / "Gimbal"
for study in ("01-Kinematics", "02-Optical-Rotation"):
    print(f"Checking {study}", flush=True)
    subprocess.run([sys.executable, "verify.py"], cwd=root / study, check=True)
print("Both studies passed.")
