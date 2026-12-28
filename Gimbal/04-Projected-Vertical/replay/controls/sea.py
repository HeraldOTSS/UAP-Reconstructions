from geo import *
from pathlib import Path
windows=[(0,352,'search'),(352,460,'early'),(460,588,'bank'),(588,948,'steady'),(948,1028,'late'),(352,1028,'tracked')]
sets=['smooth25_4','smooth35_4','raw35_4','spectral35_4']
def unwrap(x,y,k):
 h=1
 for _ in range(10):h=1/(1+k*h*h*(x*x+y*y))
 return x*h,y*h
def extract(name,k,aff=False,center=240):
 a=pd.read_csv(name+'.csv')
 a=a[(a.keep==1)&(a.peak>=.5)]
 rows=[];pts=[]
 for j,g in a.groupby('frame'):
  if len(g)<35 or (g.y<=140).sum()<5 or (g.y>=300).sum()<25:continue
  x=(g.x-g.dx/2-320).values;y=(g.y-g.dy/2-center).values
  u=g.u.values;v=g.v.values
  x1,y1=unwrap(x,y,k);x2,y2=unwrap(x+u,y+v,k)
  xx=(x1+x2)/2;yy=(y1+y2)/2;U=x2-x1;V=y2-y1
  w=np.ones(len(x))
  for step in range(6):
   w=w/w.sum()
   r=xx-w@xx;s=yy-w@yy;t=U-w@U;z=V-w@V
   if aff:
    L=np.c_[r,s];F=np.c_[t,z]
    m=np.linalg.lstsq(L*np.sqrt(w[:,None]),F*np.sqrt(w[:,None]),rcond=None)[0]
    ru,rv=(F-L@m).T
   else:
    rot=w@(r*z-s*t)/(w@(r*r+s*s))
    ru=t+rot*s;rv=z-rot*r
   if step<5:w=1/np.maximum(1,np.hypot(ru,rv)/1.5)
  if aff:
   # linear coefficients giving half curl on each coordinate
   C=np.linalg.pinv(L*np.sqrt(w[:,None]))*np.sqrt(w)
   cu=-.5*C[1];cv=.5*C[0]
  else:
   den=w@(r*r+s*s);cu=-w*s/den;cv=w*r/den
  pts.extend(np.c_[np.full(len(x),len(rows)),x1,y1,cu,cv])
  rows.append([j,len(x),w@U,w@V,(cu@U+cv@V)/D])
 j,count,du,dv,obs=np.array(rows).T
 i,x,y,cu,cv=np.array(pts).T;i=i.astype(int);j=j.astype(int)
 def predict(**kw):
  u,v=model((j,du,dv,i,x,y,None,None),coords=True,step=2 if name=='all2' else 4,**kw)
  return np.bincount(i,weights=cu*(u-x)+cv*(v-y))/D
 df=pd.DataFrame(dict(frame=j,points=count,observed=obs))
 for mode in ['zero','proj','alt','add','bank']:
  df[mode]=predict(rule=mode)
 g=(j>=460)&(j<588)
 a=(df.proj-df.zero).values;b=obs-df.zero.values
 beta=a[g]@b[g]/(a[g]@a[g])
 df['part']=predict(scale=beta)
 df['gain']=beta
 return df,predict
for k in (0,4e-7):
    df=extract('smooth25_4',k)[0]
    df.to_csv('sea_trial.csv' if k else 'sea_raw.csv',index=False)
    for low,high in [(352,1028),(948,1028)]:
        print(k,low,df[(df.frame>=low)&(df.frame<high)].iloc[:,2:8].sum())
