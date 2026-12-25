"""Run from the repository root with Python 3.12."""
import csv, hashlib, subprocess, sys
from pathlib import Path
if not __debug__:
    raise SystemExit("Run without -O.")
for line in Path('SHA256SUMS').read_text().splitlines():
    digest, filename = line.split('  ', 1)
    if hashlib.sha256(Path(filename).read_bytes()).hexdigest() != digest:
        raise SystemExit(f"Changed file: {filename}")
def records(name):
    with open('report/tables/'+name+'.csv', newline='') as f:
        return list(csv.DictReader(f))
seen=set()
frames=0
for row in records('sequences'):
    seq=records(row['family']+'-'+row['id'])
    digests=[bytes.fromhex(r['sha256_pixels']) for r in seq]
    assert len(digests)==int(row['images'])
    assert len(set(digests))==int(row['unique_within'])
    h=hashlib.sha256(b''.join(digests)).hexdigest()
    assert h==row['sha256_of_ordered_binary_hashes'] and h not in seen
    seen.add(h)
    frames+=len(seq)
assert (len(seen),frames)==(118,13462)
print(f"Verified {len(seen)} sequence digests from {frames} archived frame hashes.")
import pandas as pd, numpy as np
x=pd.read_csv('clean/joint/smooth1030-upper.csv')
scores=pd.read_csv('clean/joint/scores.csv')
assert len(x)==121
for key in ['edge38','edge20','edge10']:
    row=scores.query('case=="smooth" and cut==1030 and init==@key').iloc[0]
    rms=np.sqrt(np.mean((x[key]-x.gap)**2))
    gain=x[key].iloc[-1]-x[key].iloc[0]
    np.testing.assert_allclose([rms,gain],[row.gap_rms,row.raw_change],rtol=0,atol=1e-8)
    print(f"{key}    gain {gain:.2f} px    RMS {rms:.2f} px")
subprocess.run([sys.executable,'final/check_final.py'],check=True)
