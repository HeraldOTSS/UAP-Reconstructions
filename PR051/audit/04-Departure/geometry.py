import numpy as np,csv,itertools
def read(n):return np.loadtxt(n+'.csv',delimiter=',',skiprows=1)
def save(n,h,r):
 with open(n+'.csv','w',newline='') as f:
  c=csv.writer(f);c.writerow(h.split());c.writerows(r)
ctl=read('control')
m=np.median(read('registration')[:,2:],axis=0).reshape(2,3)
xy={int(k):m@np.r_[p*2/3,1] for k,p in zip(ctl[:,0],ctl[:,3:5])}
sht=np.loadtxt('sheet.txt');en=np.vstack([ctl[:4,:3],sht+[1,0,0]])
en[:,1:]-=en[9,1:].copy()
def norm(p):return p/np.linalg.norm(p,axis=-1,keepdims=True)
def dot(a,b):return np.sum(a*b,axis=-1)
def model(start=1157,aspect=4/3,lag=0,dist=10000,radial=25,ve=-59,vn=-14,ae=0,an=-2,bearing=14,width=59,grid=en):
 sl=22.62*1852;gr=41550;b=np.radians(bearing)
 base=np.array([gr*np.sin(b),gr*np.cos(b),-np.sqrt(sl**2-gr**2)])
 vel=np.array([ve,vn,0])/29.97
 def acc(t):return .5*np.array([ae,an,0])*((np.asarray(t)-1204)[...,None]/29.97)**2
 focus=1280*sl/width*np.array([1,aspect*720/1280])
 center=np.array([640,360])
 def axes(t):
  t=np.asarray(t)+lag
  e,n=[np.interp(t,grid[:,0],z)+np.minimum(t-1157,0)*(z[1]-z[0])/4 for z in grid[:,1:].T]
  ray=norm(base+np.stack([e,n,0*e],-1)-(t-1204)[...,None]*vel-acc(t))
  right=norm(np.cross(ray,[0,0,1]))
  return ray,right,np.cross(ray,right)
 def point(i):
  f,r,d=axes(i);u,v=(xy[i]-center)/focus
  return norm(f+u*r+v*d)*(dist+(i-1204)*radial/29.97)+acc(i)
 p=point(1204);ids=[i for i in xy if i<1204] if start=="all" else [start]
 speed=sum((1204-i)*(p-point(i)) for i in ids)/sum((1204-i)**2 for i in ids)
 def project(t,dt=0):
  f,r,d=axes(t+dt);pos=p+(np.asarray(t)-1204)[...,None]*speed-acc(t)
  return center+focus*np.stack([dot(pos,r),dot(pos,d)],-1)/dot(pos,f)[...,None]
 return project,vel*29.97+speed*29.97
