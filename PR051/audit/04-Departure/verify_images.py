import os,hashlib,subprocess,urllib.request,csv
import numpy as np, cv2
import matplotlib.pyplot as plt
def decode(file,url,sha,seconds,n,h,w):
 if not os.path.exists(file):urllib.request.urlretrieve(url,file)
 if hashlib.sha256(open(file,'rb').read()).hexdigest()!=sha:raise ValueError(file)
 data=subprocess.check_output(['ffmpeg','-v','error','-ss',str(seconds),'-i',file,'-map','0:v:0','-vf','format=gray','-frames:v',str(n),'-fps_mode','passthrough','-f','rawvideo','-'])
 return np.frombuffer(data,np.uint8).reshape(n,h,w)
a=decode('public.mp4','https://assets.realufo.org/videos/wargov/DOD_111719715.mp4','b35f5e5472fcef03a7e662d09a1964dfd81a4559d2595c1d416d0ea35463ffb1',281,146,720,1280)
w=decode('west.mov','https://sitrec.s3.us-west-2.amazonaws.com/1/Syria%20Combined%20Clip%20B%2029.97-8b0bbf42b44a.mov','8b0bbf42b44a439e1bf03546784ca4e6c4094159db5fec994cd5db96c495d0f1',38,85,1080,1920)
cv2.setNumThreads(1)
def hp(f):
 f=f.astype('f')
 return cv2.GaussianBlur(f,(0,0),1.5)-cv2.GaussianBlur(f,(0,0),8)
W={i:cv2.resize(w[i-1139],(1280,720),interpolation=cv2.INTER_AREA) for i in range(1195,1217)}
G={i:a[i-8430] for i in range(8542,8569)}
B={i:hp(v) for i,v in {**W,**G}.items()}
def loc(i,j,x,y):
 f=B[i];g=B[j]
 u=f[y-32:y+32,x-45:x+45]
 z=cv2.matchTemplate(g[y-70:y+70,x-83:x+83],u,5)
 _,v,_,(l,k)=cv2.minMaxLoc(z)
 return round(v,2),l-38,k-38
pts=[(x,y) for y in [360,465,565,650] for x in [325,440,550,730,845]]+[(x,375) for x in [960,1080,1180]]+[(320,230),(890,120),(620,355)]
def corr(u,v):
 u=u.ravel().astype(float);v=v.ravel().astype(float)
 u-=u.mean();v-=v.mean()
 return (u*v).sum()/np.sqrt((u*u).sum()*(v*v).sum()+1e-10)
def warp(f,m):return cv2.warpAffine(f,m,(1280,720))
P=pts[:23]
def register(i):
 pairs=[]
 for x,y in P:
  v,dx,dy=max(loc(i,j,x,y) for j in range(i+7346,i+7353))
  if v>=.55:pairs.append([x,y,x+dx,y+dy])
 p=np.array(pairs,dtype='f')
 m,k=cv2.estimateAffine2D(p[:,:2].copy(),p[:,2:].copy(),ransacReprojThreshold=2.5)
 return m,int(k.sum())
M={i:register(i) for i in range(1199,1205)}
def target(i):
 f=w[i-1139,270:650,500:1100]
 _,peak,_,(u,v)=cv2.minMaxLoc(cv2.blur(f,(20,20)))
 yy,xx=np.indices(f.shape)
 y,x=np.where((f>peak*.72)&(abs(xx-u)<42)&(abs(yy-v)<32))
 return np.array([x.mean()+500,y.mean()+270])
from geometry import read,ctl
np.testing.assert_allclose([[i,k,*m.flatten()] for i,(m,k) in M.items()],read('registration'),atol=.001)
for i,e,n,x,y in ctl:np.testing.assert_allclose(target(int(i)),[x,y],atol=.01)
from scipy.ndimage import gaussian_filter1d as smooth
def getframes(file,t,n,h,w):
 b=subprocess.check_output(['ffmpeg','-threads','4','-v','error','-ss',str(t),'-i',file,'-vf','format=gray','-frames:v',str(n),'-fps_mode','passthrough','-f','rawvideo','-'])
 return np.frombuffer(b,np.uint8).reshape(n,h,w)
P=getframes('public.mp4',186,90,720,1280)
L=getframes('public.mp4',285,14,720,1280)
groups=[('Earlier • moving right',P,5580,[(8,724,343),(10,797,341),(12,879,339),(14,965,337),(16,1050,333)]),
 ('Earlier • moving left',P,5580,[(74,1090,320),(76,970,320),(78,880,320),(80,795,320),(82,725,320)]),
 ('Final • moving right',L,8550,[(5,570,218),(6,690,223),(7,810,230),(8,930,234),(9,1060,242)])]
X=np.arange(-600,601)
def norm(a):return a/a.sum()
def span(a):
 lo,hi=np.searchsorted(np.cumsum(norm(a)),[.05,.95])
 return hi-lo
def measure(k,cut,pad):
 _,a,base,centers=groups[k]
 ans=[]
 for i,x,y in centers:
  r=(155 if k==2 else 70)+pad
  Y,U=np.mgrid[y-22:y+23,x-r:min(1280,x+r+1)]
  f=a[i,:,x-r:min(1280,x+r+1)].astype(float)
  w=np.maximum(0,(f-smooth(f,17,axis=0))[y-22:y+23]-cut)
  w[(U<680)&(U>600)&(Y>320)]=0
  if i in (10,12) and k==0:w[(U<750)&(Y>=345)]=0
  v=norm(w.sum(0));cx=U[0]@v
  ans.append((base+i,cx,span(v),norm(np.interp(X+cx,U[0],v,left=0,right=0))))
 speed=(ans[-1][1]-ans[0][1])*30/(ans[-1][0]-ans[0][0])
 return ans,speed
rows=[]
for k in range(3):
 ans,speed=measure(k,16,0)
 for frame,cx,width,p in ans:rows.append([k,frame,cx,speed,width])
np.testing.assert_allclose(rows[:10],read('calibration'),atol=.01)
np.testing.assert_allclose(np.array(rows[10:])[:,[1,2,4]],read('observed')[:,[1,5,9]],atol=.01)
for row in read('observed'):
 _,frame,cut,x,y,cx,cy,*_=row
 f=L[int(frame)-8550].astype(float)
 Y,U=np.mgrid[int(y)-22:int(y)+23,int(x)-155:int(x)+156]
 weights=np.maximum(0,(f-smooth(f,17,axis=0))[Y,U]-cut)
 np.testing.assert_allclose((weights*Y).sum()/weights.sum(),cy,atol=.01)
print('Registration, compact centers, earlier calibration and final measurements verified.')
