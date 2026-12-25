"""Re-estimate nine axes using SciPy labeling and principal eigenvectors."""
import numpy as np,pandas as pd,subprocess,hashlib
from scipy.ndimage import label
from pathlib import Path
import sys
src=Path(sys.argv[1])
assert hashlib.sha256(src.read_bytes()).hexdigest()=='78a347be1bd12e28b26ca435d7bd30f4c746e20b34586d3ff1bd074a62e386cd'
raw=subprocess.check_output(['ffmpeg','-cpuflags','0','-v','error','-i',str(src),'-an','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo','-'])
x=np.frombuffer(raw,'u1').reshape(1031,480,640)[:,202:278,272:368]
a=[]
for white,black in [(110,15),(85,30),(135,5)]:
 for rows in [slice(None),slice(None,None,2),slice(1,None,2)]:
  z=[]
  for i,img in enumerate(x):
   if i==371:z.append(np.nan);continue
   m=img[rows]
   lab,n=label(m>white if i<371 else m<black,np.ones((3,3)))
   y,u=np.nonzero(lab==1+np.bincount(lab.ravel())[1:].argmax())
   r=np.column_stack([u,y*(rows.step or 1)]).astype(float);r-=r.mean(0)
   v=np.linalg.eigh(r.T@r)[1][:,-1]
   z.append((np.degrees(np.arctan2(v[1],v[0]))+90)%180-90)
  a.append(z)
a=np.asarray(a).T
orig=pd.read_csv('data/axes.csv').values
print('finite estimates, max error',np.isfinite(a).sum(),np.nanmax(abs(a-orig)))
np.testing.assert_allclose(a,orig,atol=1e-8,rtol=0)
