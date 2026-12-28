from pathlib import Path
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parent
def read(name): return pd.read_csv(root/(name+'.csv'))
def check(x,y,tol=1e-7): np.testing.assert_allclose(x,y,rtol=0,atol=tol,equal_nan=False)
# Study 1. Estimate translation plus small in-plane rotation per ten-frame step.
patch=read('patches')
deltas=[]
for i in range(0,1030,10):
    rows=patch[(patch.start==i)&(patch.end==i+10)&(patch.ncc>=.72)]
    xy=rows[['x','y']].to_numpy()-[317,240]
    displacement=rows[['dx','dy']].to_numpy()
    tangents=xy[:,::-1]*[-1,1]
    use=np.linalg.norm(displacement-np.median(displacement,axis=0),axis=1)<8
    assert use.sum()>=3
    for _ in range(4):
        q=tangents[use]-tangents[use].mean(axis=0)
        rot=(q*displacement[use]).sum()/max(1,(q*q).sum())
        residual=displacement-rot*tangents
        delta=np.median(residual[use],axis=0)
        good=np.linalg.norm(residual-delta,axis=1)<4
        if good.sum()>=3: use=good
    deltas.append(delta)
dx,dy=np.array(deltas).T
att=read('attitude')
check(att.frame,np.arange(0,1031,10))
b,a=np.radians(att[['bank_deg','az_display_deg']].to_numpy().T)
p=np.radians(3.6)/np.cos(b)
e=np.radians(-2)
# Project the model up vector onto right and up in the image.
right=-np.sin(b)*np.cos(a)+np.sin(p)*np.cos(b)*np.sin(a)
up=np.sin(b)*np.sin(e)*np.sin(a)+np.sin(p)*np.cos(b)*np.sin(e)*np.cos(a)+np.cos(p)*np.cos(b)*np.cos(e)
angles={'projection':np.arctan2(-right,up),'bank':b,'additive':b-np.arctan(np.tan(p)*np.sin(a))}
angles['horizon']=np.arctan2(np.sin(b)*np.cos(a)-np.tan(p)*np.sin(a),np.cos(b))
angles['level']=0*b
out=[]
for key,angle in angles.items():
    path=np.r_[0,np.cumsum((dx-1j*dy)*(.35/426)*np.exp(1j*(angle[1:]+angle[:-1])/2))]
    bow=path.imag-path.real*path.imag[-1]/path.real[-1]
    print(key,path[-1],path[60],bow.min(),bow.max(),np.degrees(angle[[0,-1]]))
    out.append(pd.DataFrame(dict(rule=key,frame=att.frame,sweep=path.real,drop_deg=path.imag,bow_deg=bow,angle=np.degrees(angle))))
pd.concat(out).to_csv('pan.csv',index=False)
