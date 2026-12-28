import numpy as np,pandas as pd,glob
from numpy import sin,cos,tan,arctan2,sqrt
D=np.pi/180;kt=1852/3600;dt=4*1001/30000
B=-np.loadtxt(glob.glob('Tilt*')[0],delimiter=',',skiprows=1,usecols=12)*D
def hud(name):
 j,v=np.loadtxt(name+'.csv',delimiter=',',skiprows=1).T
 return np.interp(np.arange(len(B)),j,v)*D
A=hud('AZ');E=hud('El')
def load(name='smooth25_4',fixed=False):
 d=pd.read_csv(name+'.csv').query('keep==1')
 rows=[];pts=[];ids=[];weights=[]
 for j,g in d.groupby('frame'):
  if len(g)<35:continue
  top=g[g.y<=140];bot=g[g.y>=300]
  if fixed:top=top[top.y==110];bot=bot[bot.y==330]
  xx=np.intersect1d(top.x,bot.x)
  if len(xx)<5 or np.ptp(xx)<90:continue
  J=len(rows)
  rows.append([j,g.u.median(),g.v.median()])
  w=(xx-xx.mean())/np.sum((xx-xx.mean())**2)*150
  for h,sign in [(top,-1),(bot,1)]:
   for x in xx:
    t=h[h.x==x]
    ids.append(np.arange(len(pts),len(pts)+len(t)))
    weights.append([J,w[xx==x][0]*sign])
    pts.extend(np.c_[np.full(len(t),J),t.x-t.dx/2-320,t.y-t.dy/2-240,t.v])
 r=np.array(rows);i,x,y,v=np.array(pts).T;i=i.astype(int)
 mx=max(map(len,ids)); index=np.array([np.pad(t,(0,mx-len(t)),constant_values=-1) for t in ids])
 z,w=np.array(weights).T
 def gap(v):
  return np.bincount(z.astype(int),weights=w*np.nanmedian(np.r_[v,np.nan][index],axis=1))
 return r[:,0].astype(int),r[:,1],r[:,2],i,x,y,gap,gap(v)
def theta(b,a,e,p,rule):
 p=p*D/cos(b)
 if rule=='alt':return arctan2(sin(b)*cos(a)+tan(p)*sin(a),cos(b))
 if rule=='bank':return b
 if rule=='add':return b+np.arctan(tan(p)*sin(a))
 if rule=='zero':return b*0
 return arctan2(sin(b)*cos(a)+cos(b)*sin(p)*sin(a),cos(b)*cos(p)*cos(e)-(sin(b)*sin(a)-cos(b)*sin(p)*cos(a))*sin(e))
def model(data,rule='proj',alt=25000,tas=369,wind=0,direction=0,fov=.7,pitch=3.6,offset=0,azoff=0,matched=True,sphere=True,k=0,rolloff=0,climb=0,aspect=1,coords=False,scale=1.,lag=0,blur=1,step=4):
 dt=step*1001/30000
 j,du,dv,i,x,y,gap,obs=data
 f=213/tan(fov*D/2);fy=f*aspect;H=alt*.3048
 a=A+azoff*D;e=E+offset*D;t=theta(B,a,e,pitch,rule)
 if blur>1:
  from scipy.ndimage import uniform_filter1d
  t=uniform_filter1d(t,blur)
 t=scale*t[np.clip(np.arange(len(t))+lag,0,len(t)-1)]+rolloff*D
 # local x right, y forward, z up; coordinated turn, horizontal wind relative to initial heading
 da=dt*9.80665*tan(B[j+step//2])/(tas*kt)
 S=dt*tas*kt*np.sinc(da/(2*np.pi))
 Vx=S*sin(da/2)+dt*wind*kt*sin(direction*D)
 Vy=S*cos(da/2)+dt*wind*kt*cos(direction*D)
 Vz=climb*dt+0*da
 a0=a[j];e0=e[j];t0=t[j]
 a1=a[j+step]+da;e1=e[j+step].copy();t1=t[j+step]
 def cast(x,y,i):
  # invert r_out=r_in*(1+k*r_in^2)
  h=1
  if k:
   for _ in range(10):h=1/(1+k*(x*x+y*y)*h*h)
  u=x*h/f;v=y*h/fy
  U=u*cos(t0[i])-v*sin(t0[i]);V=u*sin(t0[i])+v*cos(t0[i])
  forward=cos(e0[i])+V*sin(e0[i]);Z=sin(e0[i])-V*cos(e0[i])
  X=forward*sin(a0[i])+U*cos(a0[i]);Y=forward*cos(a0[i])-U*sin(a0[i])
  if sphere:
   R=6371000.;b=-(R+H)*Z;c=H*(2*R+H)
   s=c/(b+sqrt(b*b-(X*X+Y*Y+Z*Z)*c))
  else:s=-H/Z
  return s*X-Vx[i],s*Y-Vy[i],s*Z-Vz[i]
 def image(P,i):
  X,Y,Z=P
  U=X*cos(a1[i])-Y*sin(a1[i]);W=X*sin(a1[i])+Y*cos(a1[i])
  V=W*sin(e1[i])-Z*cos(e1[i]);L=W*cos(e1[i])+Z*sin(e1[i])
  u=f*(U*cos(t1[i])+V*sin(t1[i]))/L;v=fy*(V*cos(t1[i])-U*sin(t1[i]))/L
  h=1+k*(u*u+v*v)
  return u*h,v*h
 J=np.arange(len(j));C=cast(0,0,J)
 if matched:
  for _ in range(5):
   u,v=image(C,J);p=(u-du)/f;q=(v-dv)/fy
   a1+=(p*cos(t1)-q*sin(t1))/cos(e1)
   e1-=p*sin(t1)+q*cos(t1)
  assert np.max(np.abs(np.array(image(C,J))-[du,dv]))<1e-5
 u,v=image(cast(x,y,i),i)
 if coords:return u,v
 return gap(v-y),np.array(image(C,J))
