import numpy as np,csv,itertools
def read(n):return np.loadtxt(n+'.csv',delimiter=',',skiprows=1)
def save(n,h,r):
 with open(n+'.csv','w',newline='') as f:
  c=csv.writer(f);c.writerow(h.split());c.writerows(r)
ctl=read('control')
m=np.median(read('registration')[:,2:],axis=0).reshape(2,3)
xy={int(k):m@np.r_[p*2/3,1] for k,p in zip(ctl[:,0],ctl[:,3:5])}
xy.update({int(i):np.array([x,y]) for i,x,y in read("centers")})
sht=np.loadtxt('sheet.txt');en=np.vstack([ctl[:4,:3],sht+[1,0,0]])
en[:,1:]-=en[9,1:].copy()
def norm(p):return p/np.linalg.norm(p,axis=-1,keepdims=True)
def dot(a,b):return np.sum(a*b,axis=-1)
def model(start=1157,end=1204,aspect=4/3,lag=0,dist=10000,radial=25,ve=-59,vn=-14,ae=0,an=-2,bearing=14,width=59,grid=en):
 sl=22.62*1852;gr=41550;b=np.radians(bearing)
 base=np.array([gr*np.sin(b),gr*np.cos(b),-np.sqrt(sl**2-gr**2)])
 vel=np.array([ve,vn,0])/29.97
 def acc(t):return .5*np.array([ae,an,0])*((np.asarray(t)-1204)[...,None]/29.97)**2
 focus=1280*sl/width*np.array([1,aspect*720/1280])
 center=np.array([640,360])
 from scipy.interpolate import PchipInterpolator
 curve=PchipInterpolator(grid[:,0],grid[:,1:])
 def axes(t):
  t=np.asarray(t)+lag
  e,n=curve(t).T if t.ndim<2 else np.moveaxis(curve(t),-1,0)
  ray=norm(base+np.stack([e,n,0*e],-1)-(t-1204)[...,None]*vel-acc(t))
  right=norm(np.cross(ray,[0,0,1]))
  return ray,right,np.cross(ray,right)
 def point(i):
  f,r,d=axes(i);u,v=(xy[i]-center)/focus
  return norm(f+u*r+v*d)*(dist+(i-1204)*radial/29.97)+acc(i)
 p=point(end);ids=[start]
 speed=sum((end-i)*(p-point(i)) for i in ids)/sum((end-i)**2 for i in ids)
 def project(t,dt=0):
  f,r,d=axes(t+dt);pos=p+(np.asarray(t)-end)[...,None]*speed-acc(t)
  return center+focus*np.stack([dot(pos,r),dot(pos,d)],-1)/dot(pos,f)[...,None]
 def ground(t,x,y,ref=1205):
  f,r,d=axes(ref);u,v=(np.array([x,y])-center)/focus
  ray=f+u*r+v*d;pos=ray*base[2]/ray[2]+(ref-1204)*vel+acc(ref)
  f,r,d=axes(t);rel=pos-(np.asarray(t)-1204)[...,None]*vel-acc(t)
  return center+focus*np.stack([dot(rel,r),dot(rel,d)],-1)/dot(rel,f)[...,None]
 project.ground=ground
 return project,vel*29.97+speed*29.97
