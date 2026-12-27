"""Offline numerical checks in a disposable copy."""
from pathlib import Path
import tempfile,hashlib,subprocess,sys,shutil,csv,os,math
root=Path(__file__).resolve().parent
def check(ok,what):
 if not ok: raise ValueError(what)
for line in (root/'manifest.txt').read_text().splitlines():
 digest,path=line.split('  ',1)
 check(hashlib.sha256((root/path).read_bytes()).hexdigest()==digest,path)
print('Manifest verified',flush=True)
import numpy as np
def compare(a,b):
 try:return math.isclose(float(a),float(b),rel_tol=1e-6,abs_tol=1e-5) or (math.isnan(float(a)) and math.isnan(float(b)))
 except ValueError:return a==b
def table(path):
 with open(path,encoding='utf8') as f:return list(csv.reader(f))
with tempfile.TemporaryDirectory() as tmp:
 for folder,scripts,tables in [
 ('04-Departure',['predict.py','controls.py'],['components','scores','precheck','predictions']),
 ('05-Validation',['evaluate.py','bounded.py'],['selection','validation','grid','prediction','background','envelope','bounded','trials'])]:
  target=Path(tmp)/folder
  shutil.copytree(root/folder,target,ignore=shutil.ignore_patterns('*.mp4','*.mov','__pycache__'))
  for n in tables:(target/(n+'.csv')).unlink()
  for s in scripts:subprocess.run([sys.executable,s],cwd=target,check=True,stdout=subprocess.DEVNULL,env={**os.environ,'OPENBLAS_NUM_THREADS':'1'})
  for n in tables:
   name=n+'.csv';a=table(root/folder/name);b=table(target/name)
   check(len(a)==len(b) and all(len(r)==len(q) and all(compare(x,y) for x,y in zip(r,q)) for r,q in zip(a,b)),name)
   print(name,len(a)-1,'rows verified',flush=True)
cal=np.loadtxt(root/'04-Departure/calibration.csv',delimiter=',',skiprows=1)
span=1000*np.median(cal[:,4]/(.9*abs(cal[:,3])))
check(abs(span-73.57054)<.001,'blur')
obs=np.loadtxt(root/'04-Departure/observed.csv',delimiter=',',skiprows=1)
np.testing.assert_allclose(obs[-1,5:7]-obs[0,5:7],[494,23],atol=.5)
for folder,key,want in [('04-Departure/predictions.csv','long',[535,40,54,47]),('05-Validation/prediction.csv','smooth',[515,36,79,39])]:
 rows=[r for r in table(root/folder)[1:] if r[0]==key][:5]
 z=np.array([r[3:6] if key=='long' else r[2:5] for r in rows],float)
 delta=z-obs[:,[5,6,9]]
 np.testing.assert_allclose([*(z[-1,:2]-z[0,:2]),np.linalg.norm(delta[:,:2],axis=1).mean(),abs(delta[:,2]).mean()],want,atol=.5)
print('Headline comparisons verified')
