import numpy as np,pandas as pd,glob,itertools
from numpy import sin,cos,tan,arctan2
D=np.pi/180
names=['Projected','Horizon','Additive','Bank','Level']
def laws(b,a,e,p,speed,step):
 z=arctan2(sin(b)*cos(a)-sin(p)*cos(b)*sin(a),(sin(b)*sin(a)+sin(p)*cos(b)*cos(a))*sin(e)+cos(p)*cos(b)*cos(e))
 h=arctan2(sin(b)*cos(a)-tan(p)*sin(a),cos(b))
 tr=np.r_[0,np.cumsum(sin((e[:-1]+e[1:])/2)*(np.diff(a)-9.81*tan(b[:-1])*step*1001/(30000*speed*.514444)))]
 return np.c_[z,h,b-np.arctan(tan(p)*sin(a)),b,b*0]+tr[:,None]
def undo(x,k):
 u=x-[320,240];r=k*1e-7*(u*u).sum(1,keepdims=True);h=1
 for _ in range(10):h=1/(1+r*h*h)
 return u*h
def coeff(p,q,label):
 # subtract mean of training points for every held-out group
 _,i,n=np.unique(label,return_inverse=True,return_counts=True)
 assert len(n)>1
 def residual(x):
  z=x[:,0]+1j*x[:,1]
  s=np.bincount(i,z.real)+1j*np.bincount(i,z.imag)
  return z-(z.sum()-s[i])/(len(z)-n[i])
 x=residual(p);y=residual(q)
 v=np.vdot(x,y)
 return len(p),np.sum(abs(y-x)**2),v.real,v.imag
pairs=[]
def add(src,j,n,p,q,k=0,mode='col'):
 lab=p[:,0] if mode=='col' else p[:,1] if mode=='row' else p[:,0]<np.median(p[:,0])
 if len(np.unique(lab))<2:return
 pairs.append([src,j,j+n,k,mode,*coeff(undo(p,k),undo(q,k),lab)])
for src in ['smooth25_4']:
 d=pd.read_csv(src+'.csv')
 for j,g in d.query('frame>=352 and keep==1 and peak>=.5').groupby('frame'):
  if len(g)<35 or (g.y<=140).sum()<5 or (g.y>=300).sum()<25:continue
  p=g[['x','y']].values-g[['dx','dy']].values/2;q=p+g[['u','v']].values
  for k in [0,4]:
   for mode in (['col','row','half'] if src=='smooth25_4' else ['col']):
    add(src,int(j),2 if src=='all2' else 4,p,q,k,mode)
for src in ['flow','wide']:
 d=pd.read_csv(src+'.csv')
 for (j,n),g in d.groupby(['frame','step']):
  for mode in ['col','row','half','unfiltered']:
   w=g if mode=='unfiltered' else g[g.keep==1]
   add(src+str(n)+('_all' if mode=='unfiltered' else ''),j,n,w[['x','y']].values,w[['X','Y']].values,0,'col' if mode=='unfiltered' else mode)
df=pd.DataFrame(pairs,columns='source start end k mode count base real imag'.split())
df.to_csv('coefficients.csv',index=False)
def errors(g,z):
 d=z[...,g.end.values,:]-z[...,g.start.values,:]
 return g.base.values[:,None]+2*((1-cos(d))*g.real.values[:,None]-sin(d)*g.imag.values[:,None])
def summ(g,z):
 loss=errors(g,z)
 return np.sqrt(loss.sum(-2)/g['count'].sum())
j=np.arange(1030)
def hud(n):return np.interp(j,*np.loadtxt(n+'.csv',delimiter=',',skiprows=1).T)*D
b=np.loadtxt(glob.glob('Tilt*')[0],delimiter=',',skiprows=1,usecols=12)[:1030]*D
a=hud('AZ');e=hud('El')
gf=laws(b,a,e,3.6*D/cos(b),360,1)
rows=[]
for key,g in df[df.start>=352].groupby(['source','mode','k']):
 for l,r in [(352,1028),(352,460),(460,588),(588,948),(948,1028)]:
  w=g[(g.start>=l)&(g.end<=r)]
  rows.append([*key,l,r,len(w),w['count'].sum(),*summ(w,gf)])
res=pd.DataFrame(rows,columns=['source','mode','k','start','end','pairs','points']+names)
res.to_csv('go.csv',index=False)
print(res.query('(start==352 and end==1028) or (source=="smooth25_4" and mode=="col")').round(5).to_string(index=False))
t=pd.read_csv('pr.csv').query('frame<=180');h=pd.read_csv('069bar.csv')
j=t.frame.values;b=np.interp(j,h.frame,h.angle)*D
configs=[];angles=[]
for r,P,drift,s,(cx,dy),speed in itertools.product([228,230,234,236,238,242],[-4,0,3.6,7],[0,-4,4],[-1,1],[(240,223),(239,222),(241,224)],[250,360,500]):
 p=(P+drift*j/180)*D/cos(b)
 X=(t.x.values-cx)/r;Y=dy/r;Z=s*np.sqrt(1-X*X-Y*Y)
 V=sin(b)*X+cos(b)*Z
 a=arctan2(cos(b)*X-sin(b)*Z,cos(p)*Y-sin(p)*V)
 e=np.arcsin(sin(p)*Y+cos(p)*V)
 z=laws(b,a,e,p,speed,3)
 angles.append(np.stack([np.interp(np.arange(181),j,v) for v in z.T],axis=1))
 configs.append([r,P,drift,s,cx,dy,speed])
z=np.array(angles)
grid=pd.DataFrame(configs,columns='radius pitch drift sign cx dy knots'.split())
grid.to_csv('grid.csv',index_label='id')
allpr=[]
for (src,mode),g in df[df.end<=180].groupby(['source','mode']):
 for l,r in [(0,180),(0,90),(90,180)]:
  w=g[(g.start>=l)&(g.end<=r)]
  out=pd.DataFrame(summ(w,z),columns=names)
  out['winner']=out.idxmin(axis=1)
  allpr.append(out.assign(source=src,mode=mode,start=l,end=r,pairs=len(w),points=w['count'].sum(),id=out.index))
pr=pd.concat(allpr)
pr.to_csv('pr_results.csv.gz',index=False,compression={'method':'gzip','mtime':0})
print(pr.query('start==0 and end==180').groupby(['source','mode','winner']).size().unstack(fill_value=0))
m=pr.query("source=='flow3' and mode=='col'").merge(grid.rename_axis('id').reset_index(),on='id')
print(m.query('radius==236 and pitch==3.6 and drift==0 and cx==240 and knots==360').round(5).to_string(index=False))
print(m.groupby(['start','end','sign','winner']).size())
# check against explicit withheld point predictions
for src,step,xangles in [('smooth25_4',4,gf),('flow',3,z[0])]:
 data=pd.read_csv(src+'.csv')
 for j in ([352,500,968] if step==4 else [0,90,177]):
  g=data[(data.frame==j)&(data.keep==1)]
  if step==4:
   p=g[['x','y']].values-g[['dx','dy']].values/2;q=p+g[['u','v']].values
  else:
   g=g[g.step==3];p=g[['x','y']].values;q=g[['X','Y']].values
  ang=xangles[j+step]-xangles[j]
  dif=(q[:,0]+1j*q[:,1])[:,None]-(p[:,0]+1j*p[:,1])[:,None]*np.exp(1j*ang)
  total=0
  for x in np.unique(p[:,0]):
   mask=p[:,0]==x;total+=(abs(dif[mask]-dif[~mask].mean(0))**2).sum(0)
  w=df[(df.source==('flow3' if step==3 else src))&(df.k==0)&(df.start==j)&(df['mode']=='col')]
  np.testing.assert_allclose(total,errors(w,xangles)[0],atol=1e-7)
print('six direct checks passed')
meas=[]
for src in ['flow','wide']:
 for step,g in pd.read_csv('069'+src+'.csv').groupby('step'):
  for l,r in [(0,90),(90,180),(0,180)]:
   w=g[(g.j>=l)&(g.j+step<=r)]
   assert len(w)*step==r-l and w.kept.min()>=6
   meas.append([src,step,l,r,w.rot.sum()])
pd.DataFrame(meas,columns=['source','step','start','end','rotation']).to_csv('measured.csv',index=False)
for l,r in [(0,90),(90,180),(0,180)]:
 change=(z[:,r]-z[:,l])/D
 print(l,r,change.min(0).round(3),change.max(0).round(3))
pd.DataFrame((z[:,180]-z[:,0])/D,columns=names).to_csv('motion.csv',index_label='id')
