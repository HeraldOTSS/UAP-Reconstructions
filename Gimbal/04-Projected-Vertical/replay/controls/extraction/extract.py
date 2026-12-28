import os,hashlib,cv2 as cv,numpy as np
from pathlib import Path
cv.setNumThreads(1)
src=Path('navy.mp4')
if not src.exists():src=Path('../navy.mp4')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='02ec3458ad40d9db1d5385291c3fba53bfa7cf68113335a58e602967784cd559'
v=cv.VideoCapture(str(src))
A={}
for n in range(1029):
 ok,f=v.read()
 if n>=0:A[n]=cv.cvtColor(f,cv.COLOR_BGR2GRAY)
mask=np.zeros((480,640),np.uint8);mask[70:395,124:509]=1
for x,y,u,w in [(126,90,209,161),(125,211,189,246),(218,149,413,219),(399,143,509,221),(285,222,352,261),(461,264,509,395),(480,140,509,266)]:mask[y:w,x:u]=0
clear=cv.distanceTransform(mask,cv.DIST_C,3)
grid=np.array([(x,y) for y in range(90,380,10) for x in range(140,501,12)],'f')
def sample(P):return clear[np.rint(P[:,1]).astype(int),np.rint(P[:,0]).astype(int)]
def lk(a,b,P,D,w):
 Q,status,_=cv.calcOpticalFlowPyrLK(a,b,P,(P+D).astype('f'),winSize=(w,w),maxLevel=0,criteria=(3,24,.005),flags=cv.OPTFLOW_USE_INITIAL_FLOW,minEigThreshold=1.e-6)
 return Q-P,status.ravel()
def pre(a,kind):
 if kind=='raw':return a
 s=cv.GaussianBlur(a,(5,7),1.0,sigmaY=1.45).astype('f')
 return np.clip(128+6*(s-cv.GaussianBlur(s,(0,0),10)),0,255).astype('uint8')
def phase(a,b,P,D,w):
 # tapered local spectral registration on integer-grid crops around predicted shift
 h=w//2;win=np.outer(np.hanning(w),np.hanning(w))
 def fft(img,pts):
  sub=np.array([img[y-h:y+h+1,x-h:x+h+1] for x,y in pts],float)
  return np.fft.fft2(win*(sub-sub.mean((1,2),keepdims=True)))
 U=np.rint(P).astype(int);d=np.rint(D).astype(int)
 Z=fft(b,U+d)*fft(a,U).conj()
 f=np.fft.fftfreq(w);r2=f[:,None]**2+f**2
 C=np.fft.ifft2(Z/(abs(Z)+1)**.65*np.exp(-r2/.045)).real
 yy,xx=np.mgrid[-1:2,-1:2]
 a0=np.stack([np.ones(9),xx.ravel(),yy.ravel(),(xx*xx).ravel(),(yy*yy).ravel(),(xx*yy).ravel()],1)
 c=C[:,yy,xx].reshape(len(U),9)@np.linalg.pinv(a0).T
 _,x,y,u,t,s=c.T;det=4*u*t-s*s
 z=np.c_[(s*y-2*t*x)/det,(s*x-2*u*y)/det]
 return d+z,(det>0)&(u<0)&(np.linalg.norm(z,axis=1)<4)
def measure(j,n,kind,w):
 a=pre(A[j],kind);b=pre(A[j+n],kind)
 # global translation only, no orientation inputs
 _,pk,_,(x,y)=cv.minMaxLoc(cv.matchTemplate(b[185:391,130:510],a[298:365,158:378],cv.TM_CCOEFF_NORMED))
 D=np.array([x-28,y-113],'f')
 P=grid-D/2
 g=(sample(P)>=w//2+2)&(sample(P+D)>=w//2+2)
 P=P[g]
 if kind=='spectral':
  # integer recenter via local peak, independent of LK
  U=np.rint(P).astype(int);h=w//2
  offsets=[]
  for x,y in U:
   X,Y=(np.array([x,y])+D).astype(int)
   _,_,_,(u,v)=cv.minMaxLoc(cv.matchTemplate(b[Y-h-5:Y+h+6,X-h-5:X+h+6],a[y-h:y+h+1,x-h:x+h+1],cv.TM_CCOEFF_NORMED))
   offsets.append(D+[u-5,v-5])
  T,g=phase(a,b,P,np.array(offsets),w);e=np.zeros(len(T))
 else:
  T,g=lk(a,b,P,D,w)
  back,ok=lk(b,a,P+T,-T,w)
  e=np.linalg.norm(T+back,axis=1)
  g=(g>0)&(ok>0)&(e<1.25)
 g=g&(np.linalg.norm(T-D,axis=1)<6)
 return np.c_[np.full(len(P),j),P+D/2,T,e,g,np.tile(D,(len(P),1)),np.full(len(P),pk)]
if __name__=='__main__':
 for kind,w,n in [('smooth',25,4),('smooth',35,4),('raw',35,4),('spectral',35,4)]:
  L=[]
  for lo,hi in [(0,1028)]:
   for j in range(lo,hi-n+1,n):
    L.append(measure(j,n,kind,w))
  np.savetxt(f'{kind}{w}_{n}.csv',np.vstack(L),delimiter=',',header='frame,x,y,u,v,return_error,keep,dx,dy,peak',comments='',fmt='%.7f')
  print(kind,w,n,flush=True)
