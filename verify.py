"""Run the five Gimbal studies’ and GoFast companion’s saved-data checks from any directory."""
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise SystemExit("Run with Python assertions enabled.")

root = Path(__file__).resolve().parent / "Gimbal"
for study in ("01-Kinematics", "02-Optical-Rotation", "03-Range-Argument/audit", "04-Projected-Vertical", "05-Apparent-Size"):
    print(f"Checking {study}", flush=True)
    subprocess.run([sys.executable, "verify.py"], cwd=root / study, check=True)
print("Checking GoFast", flush=True)
subprocess.run([sys.executable, "check.py"], cwd=root.parent / "GoFast", check=True)
print("All five Gimbal entries and the GoFast companion passed.")
