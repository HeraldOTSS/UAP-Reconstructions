"""Reproduce the original experiment and rescore without adjusting angles to later readings."""
import zipfile,io,sys,tempfile
from pathlib import Path
import numpy as np,pandas as pd
src=Path(__file__).resolve().parent
def read(name,file):
 with zipfile.ZipFile(src.parent/'data'/(name+'.zip')) as z:
  return pd.read_csv(io.BytesIO(z.read(file)))
temp=tempfile.TemporaryDirectory()
with zipfile.ZipFile(src.parent/'data/GoFast-Elevation-Results.zip') as z:z.extractall(temp.name)
sys.path.insert(0,temp.name)
from recover import IN,register,roll,run,RULES,DT
data=read('GoFast-Clean-Audit','readings.csv')
old=read('GoFast-Elevation-Results','predictions.csv')
keys=read('GoFast-Elevation-Results','score/El.csv').query('408<Frame<=965')
b=-np.radians(np.loadtxt(next(IN.glob('Tilt*')),delimiter=',',skiprows=1,usecols=12))
a=np.loadtxt(IN/'AZ.csv',delimiter=',',skiprows=1)
az=np.interp(np.arange(len(b)),*a.T)
head=np.r_[0,np.cumsum(np.degrees(9.80665*np.tan(b[408:965])*DT/4/(369*1852/3600)))]
t=np.arange(413,966,6)
ref=data.El.values[t]
h=head[t-408]+data.AZ.values[t]-data.AZ[408]
def rms(x):return np.sqrt(np.mean(np.square(x)))
def evaluate():
 d=register()
 cases={'raw':{},'corrected':{},'wind':dict(along=101*np.cos(np.deg2rad(75-235)),cross=101*np.sin(np.deg2rad(75-235)))}
 summary=[];series=[];frames=[]
 for mode,extra in cases.items():
  for j in range(-10,11):
   for r in RULES:
    init=-27+j/20
    g=run(d,r,'raw' if mode=='raw' else 'corrected',initial=init,**extra)
    E=np.interp(t,g.frame,g.El);P=np.interp(t,g.frame,g.pan)
    e=E-ref;p=P-h
    key=np.interp(keys.Frame,g.frame,g.El)-keys.El
    summary.append([mode,r,init,rms(key),rms(e),rms(np.maximum(abs(e)-.5,0)),np.sum(abs(e)<=.5),rms(p),np.hypot(rms(e),rms(p)),E[-1],P[-1],np.mean(e)])
    if not j:
     if mode!='wind':
      og=old.query("case=='base' and rule==@r and mode==@mode")
      np.testing.assert_allclose(g[['El','pan']],og[['El','pan']],atol=1.e-10,rtol=0)
     series.append(pd.DataFrame(dict(mode=mode,rule=r,frame=t,El=E,pan=P,display=ref,bearing=h)))
     frames.append(g[g.frame<=968].assign(mode=mode,rule=r))
 s=pd.DataFrame(summary,columns='mode rule anchor keyRMS elRMS outside inside panRMS joint endEl endPan bias'.split())
 s.to_csv(src/'scores.csv',index=False)
 pd.concat(series).to_csv(src/'samples.csv',index=False)
 pd.concat(frames).to_csv(src/'paths.csv',index=False)
 print(s.query('anchor==-27').round(3).to_string(index=False))
 for mode in cases:
  g=s.query('mode==@mode').pivot(index='anchor',columns='rule',values='elRMS')
  print(mode,g.idxmin(axis=1).value_counts().to_dict(),(g.PV<g.Additive).sum(),g.iloc[[0,10,20]].round(3))
 print('reference end',h[-1])
if __name__=='__main__':evaluate()
