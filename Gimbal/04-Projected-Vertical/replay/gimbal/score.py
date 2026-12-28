import numpy as np,pandas as pd,json
from numpy import cos,sin,tan,arctan2,arctan
D=np.pi/180
t=pd.read_csv('attitude.csv')
f=np.arange(1031)
a=np.interp(f,t.frame,t.az_display_deg)
b=np.interp(f,t.frame,t.bank_deg)
u=json.load(open('bank_calibration.json'))
bb=np.interp(f,u['frames'],[-r['both']['bank_deg'] for r in u['rows']])
aa=np.array([r['az_deg'] for r in json.load(open('hud_pixels.json'))['rows']],float);aa[662:665]=-19
rules=['Projected','Horizon','Additive','Bank','Level']
def laws(A=a,B=b,P=3.6,E=-2,speed=360):
 A=A*D;B=B*D;p=P*D/cos(B);e=E*D
 v=arctan2(sin(B)*cos(A)-sin(p)*cos(B)*sin(A),(sin(B)*sin(A)+sin(p)*cos(B)*cos(A))*sin(e)+cos(p)*cos(B)*cos(e))
 h=arctan2(sin(B)*cos(A)-tan(p)*sin(A),cos(B))
 heading=np.r_[0,np.cumsum(-9.81*tan(B[:-1])/(speed*.514444)*1001/30000)]
 return np.c_[v,h,B-arctan(tan(p)*sin(A)),B,B*0]+(sin(e)*(heading+A))[:,None]
def smooth(y,n):return np.convolve(np.pad(y,n,mode='edge'),np.ones(2*n+1)/(2*n+1),'valid')
models={'main':laws(),'smooth':laws(smooth(a,15),b),'hud':laws(aa,bb),'early':laws(np.interp(f-3,f,a),np.interp(f-3,f,b)),'late':laws(np.interp(f+3,f,a),np.interp(f+3,f,b)),'low':laws(P=2,E=-3,speed=320),'high':laws(P=5,E=-1,speed=400)}
def inv(x,k):
 r=x-[317.5,241.5];s=k*1e-7*(r*r).sum(1,keepdims=True);h=1
 for _ in range(10):h=1/(1+s*h*h)
 return r*h
rows=[]
def score(name,i,j,p,q):
 # Each row of W predicts a held-out feature from training points.
 for axis in (0,1):
  if axis and name!='survey':continue
  M=(p[:,axis,None]!=p[:,axis]).astype(float)
  if M.sum(1).min()<2:continue
  W=M/M.sum(1)[:,None]
  for mode in (['column','gradient','median'] if axis==0 and name=='survey' else ['row' if axis else 'column']):
   U=W.copy()
   if mode=='gradient':
    y=p[:,1];dy=y-U@y;v=y[None,:]-(U@y)[:,None];den=(U*v*v).sum(1)
    if den.min()<1:continue
    U+=dy[:,None]*U*v/den[:,None]
   for tag,arr in (models.items() if mode=='column' and name=='survey' else [('main',models['main'])]):
    ang=arr[j]-arr[i]
    for k in ([-1,0,1,4] if tag=='main' and mode=='column' and name=='survey' else [0]):
     x=inv(p,k);z=inv(q,k)
     r=x[:,0,None]+1j*x[:,1,None];dest=z[:,0,None]+1j*z[:,1,None]
     residual=dest-r*np.exp(1j*ang)
     if mode=='median':
      fit=np.zeros_like(residual)
      for val in np.unique(p[:,0]):
       m=p[:,0]==val
       fit[m]=np.median(residual[~m].real,0)+1j*np.median(residual[~m].imag,0)
     else:fit=U@residual
     err=abs(residual-fit)
     rows.append([name,mode,tag,k,i,j,j-i,len(x),*np.sum(err**2,axis=0),*err.sum(0)])
for (i,j),g in pd.read_csv('cloud_matches.csv').groupby(['frame0','frame1']):
 score('survey',i,j,g[['x0','y0']].values,g[['x1','y1']].values)
for i,g in pd.read_csv('tracks.csv').groupby('start'):
 g=g[(g[['n5','n10','nchain']].min(axis=1)>=.72)&(g.edge==0)]
 if len(g)<6 or np.ptp(g.x)<126 or np.ptp(g.y)<32:continue
 for n,cols in [('direct',['dx','dy']),('chain',['cx','cy'])]:score(n,i,i+10,g[['x','y']].values,g[cols].values)
for i,g in pd.read_csv('patches.csv').query('ncc>=.72').groupby('start'):
 p=g[['x','y']].values;q=g[['dx','dy']].values
 m=np.linalg.norm(q-np.median(q,axis=0),axis=1)<8
 for _ in range(4):
  t0=p[:,::-1]*[-1,1];z=t0[m]-t0[m].mean(0);r=(z*q[m]).sum()/max(1,(z*z).sum())
  w=q-r*t0;ok=np.linalg.norm(w-np.median(w[m],axis=0),axis=1)<4
  if ok.sum()>=3:m=ok
 score('other',int(i),int(i+10),p[m],p[m]+q[m])
s=pd.DataFrame(rows,columns='source mode tag k start end step n'.split()+rules+['abs'+x for x in rules])
s.to_csv('pairs.csv',index=False)
main=s.query("source=='survey' and mode=='column' and tag=='main' and k==0")
assert len(main)==615 and main.n.sum()==8120
out=[]
def show(label,d):
 rms=np.sqrt(d[rules].sum().values/d.n.sum());mae=d[['abs'+x for x in rules]].sum().values/d.n.sum()
 out.append([label,len(d),d.n.sum(),*rms,*mae])
show('All',main)
for n,g in main.groupby('step'):show(str(n)+' frames',g)
for i,j in [(0,600),(600,860),(860,930),(930,1030)]:
 show(str(i)+'-'+str(j),main[(main.start>=i)&(main.end<=j)])
show('Outside roll',main[(main.end<=860)|(main.start>=930)])
for key,g in s.groupby(['source','mode','tag','k']):
 if key!=('survey','column','main',0):show('/'.join(map(str,key)),g)
o=pd.DataFrame(out,columns=['test','pairs','n']+rules+['mae'+x for x in rules])
o.to_csv('results.csv',index=False)
print(o.iloc[:,:8].round(5).to_string(index=False))
# Delete each time region including all pairs touching that region
blocks=[]
for length in (50,100,200):
 for l in range(0,1030,length):
  r=min(l+length,1030)
  for kind,g in [('inside',main[(main.start>=l)&(main.end<=r)]),('omitted',main[(main.end<l)|(main.start>r)])]:
   blocks.append([length,l,r,kind,g.n.sum(),*np.sqrt(g[rules].sum().values/g.n.sum())])
z=pd.DataFrame(blocks,columns=['length','start','end','kind','n']+rules)
z.to_csv('blocks.csv',index=False)
for length,d in z.query('kind=="omitted"').groupby('length'):
 delta=d[rules[1:]].sub(d.Projected,axis=0)
 print(length,delta.min().round(5).values,delta.max().round(5).values)
# Cross-check via physical unit vectors in right, forward, up coordinates
A=a*D;B=b*D;P=3.6*D/cos(B);E=-2*D
up=np.c_[-sin(B),-sin(P)*cos(B),cos(B)*cos(P)]
right=np.c_[cos(A),-sin(A),0*A]
sky=np.c_[-sin(A)*sin(E),-cos(A)*sin(E),0*A+cos(E)]
check=arctan2(-(up*right).sum(1),(up*sky).sum(1))
np.testing.assert_allclose(check,models['main'][:,0]-models['main'][:,-1],atol=1e-12)
# Only angular increments affect scores
np.testing.assert_allclose(np.diff(models['main']+.2,axis=0),np.diff(models['main'],axis=0),atol=1e-12)
print('Axis and constant-offset checks passed')
# Broader nuisance model. Fit symmetric linear stretch before rotation.
stress=[]
for (i,j),g in pd.read_csv('cloud_matches.csv').groupby(['frame0','frame1']):
 p=g[['x0','y0']].values;q=g[['x1','y1']].values
 x,y=(p-p.mean(0)).T;Z=x*0
 X=np.stack([np.c_[Z+1,Z,x,Z,y],np.c_[Z,Z+1,Z,y,x]],axis=1)
 ang=models['main'][j]-models['main'][i]
 target=((q[:,0]+1j*q[:,1])[:,None]*np.exp(-1j*ang))
 Y=np.stack([target.real,target.imag],axis=1)
 total=0;n=0
 for col in np.unique(p[:,0]):
  m=p[:,0]==col
  coef,_,rank,_=np.linalg.lstsq(X[~m].reshape(-1,5),Y[~m].reshape(-1,5),rcond=None)
  if rank<5:continue
  total+=((X[m]@coef-Y[m])**2).sum((0,1));n+=m.sum()
 stress.append([i,j,n,*total])
stress=pd.DataFrame(stress,columns=['start','end','n']+rules)
stress.to_csv('strain.csv',index=False)
print('symmetric',stress.n.sum(),np.sqrt(stress[rules].sum()/stress.n.sum()).round(5).values)
