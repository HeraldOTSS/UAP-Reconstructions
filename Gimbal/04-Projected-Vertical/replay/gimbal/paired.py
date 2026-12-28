"""Recompute both predictors with literal column holdouts, retaining common patch starts."""
import numpy as np
import pandas as pd
from pathlib import Path

# Reuse only the saved attitude inputs. Construct the angles here with vector products.
t=pd.read_csv('attitude.csv')
frames=np.arange(1031)
a,b=[np.deg2rad(np.interp(frames,t.frame,x)) for x in (t.az_display_deg,t.bank_deg)]
p=np.deg2rad(3.6)/np.cos(b)
e=np.deg2rad(-2)
up=np.column_stack([-np.sin(b),-np.sin(p)*np.cos(b),np.cos(p)*np.cos(b)])
sight=np.column_stack([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.full(len(a),np.sin(e))])
right=np.cross(sight,[0,0,1])
vertical=np.cross(right,sight)
pv=np.arctan2(-(up*right).sum(1),(up*vertical).sum(1))
add=b-np.arctan(np.tan(p)*np.sin(a))
turn=np.r_[0,np.cumsum(-9.81*np.tan(b[:-1])*1001/(30000*360*.514444))]
angles=np.stack([pv,add],axis=1)+np.sin(e)*(turn+a)[:,None]

m=pd.read_csv('cloud_matches.csv')
m['gap']=m.frame1-m.frame0
key=['frame0','x0','y0']
assert set(m.gap)=={5,10,15} and not m.duplicated(key+['gap']).any()
common=m[m.groupby(key).gap.transform('size')==3]
out=[]
for sample,data in [('all',m),('common',common)]:
    for (i,j),g in data.groupby(['frame0','frame1']):
        start=g[['x0','y0']].to_numpy()
        end=g[['x1','y1']].to_numpy()
        labels=start[:,0]
        if len(g)-np.unique(labels,return_counts=True)[1].max()<2:
            continue
        sums=[]
        for theta in angles[j]-angles[i]:
            C,S=np.cos(theta),np.sin(theta)
            pred=start@np.array([[C,S],[-S,C]])
            residual=end-pred
            errors=np.empty_like(residual)
            for x in np.unique(labels):
                hold=labels==x
                errors[hold]=residual[hold]-residual[~hold].mean(0)
            sums.append(np.square(errors).sum())
        out.append([sample,i,j,j-i,len(g),*sums])
d=pd.DataFrame(out,columns='sample start end step n Projected Additive'.split())
d.to_csv('paired.csv',index=False)
old=pd.read_csv('pairs.csv').query("source=='survey' and mode=='column' and tag=='main' and k==0")
cols=['start','end','n','Projected','Additive']
np.testing.assert_allclose(d.query("sample=='all'")[cols],old[cols],atol=1e-8,rtol=0)
c=d.query("sample=='common'")
assert (c.groupby('start').size()==3).all() and (c.groupby('start').n.nunique()==1).all()
summary=[]
for sample,g in d.groupby('sample'):
    for step,z in [(0,g),*g.groupby('step')]:
        u,v=np.sqrt(z[['Projected','Additive']].sum()/z.n.sum())
        summary.append([sample,step,len(z),z.n.sum(),u,v,v-u,100*(1-u/v),(z.Projected<z.Additive).sum()])
s=pd.DataFrame(summary,columns='sample step pairs matches PV additive difference percent pv_lower'.split())
s.to_csv('comparison.csv',index=False)
print(s.to_string(index=False))
