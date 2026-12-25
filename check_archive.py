"""Verify the separate ZIP and every member without extracting files."""
from pathlib import Path
import hashlib,sys,zipfile
if len(sys.argv)!=2:
    raise SystemExit('Pass the path to Gimbal-Paper-One-Evidence.zip')
expected=Path(__file__).with_name('EVIDENCE.sha256').read_text().split()[0]
with open(sys.argv[1],'rb') as f:
    if hashlib.file_digest(f,'sha256').hexdigest()!=expected:
        raise SystemExit('The ZIP differs from the identified edition.')
with zipfile.ZipFile(sys.argv[1]) as z:
    names={'SHA256SUMS'}
    for line in z.read('SHA256SUMS').decode().splitlines():
        digest,name=line.split('  ',1)
        if name in names: raise SystemExit('Duplicate manifest entry '+name)
        names.add(name)
        with z.open(name) as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=digest:
                raise SystemExit('Changed member '+name)
    if sorted(names)!=sorted(z.namelist()): raise SystemExit('Unexpected archive contents')
print(f'ZIP and all {len(names)-1} listed members verified.')
