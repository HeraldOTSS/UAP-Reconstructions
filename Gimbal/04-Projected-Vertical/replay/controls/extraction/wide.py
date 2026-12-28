import numpy as np, cv2 as c,pandas as pd,sys
c.setNumThreads(1)
i=sys.argv[1]
a=np.load(i+'.npy','r')
if i=='069':
 mask=np.zeros(a.shape[1:],np.uint8);mask[50:405,34:400]=1
 for l,t,r,b in [(145,72,346,222),(25,203,135,270),(193,205,280,283),(340,118,402,271),(200,342,274,372)]:mask[t:b,l:r]=0
else:
 mask=np.zeros(a.shape[1:],np.uint8);mask[73:388,132:458]=1
 for l,t,r,b in [(186,108,446,269),(120,207,197,250),(130,70,230,135),(320,72,460,150),(249,252,385,365),(392,221,460,277)]:mask[t:b,l:r]=0
if i=="069":mask[65:280,105:370]=0;mask[335:380,185:290]=0
def pre(f):
 f=c.GaussianBlur(f,(5,5),1.1).astype('float32')
 return f-c.GaussianBlur(f,(0,0),6)
def fit(j,n,size):
 f,g=pre(a[j]),pre(a[j+n]);r=62;w=size
 valid=c.erode(mask,np.ones((w*2+9,w*2+9),np.uint8))
 vals=[]
 for y,x in np.argwhere(valid[::22,::22])*22:
  patch=f[y-w:y+w,x-w:x+w]
  if patch.std()<1:continue
  l=max(0,x-w-r);t=max(0,y-w-r)
  corr=c.matchTemplate(g[t:y+w+r,l:x+w+r],patch,c.TM_CCOEFF_NORMED)
  _,pk,_,(u,v)=c.minMaxLoc(corr)
  X=l+u+w;Y=t+v+w
  if pk<.68 or not valid[Y,X] or min(u,v,corr.shape[1]-1-u,corr.shape[0]-1-v)<1:continue
  def sub(z):return .5*(z[0]-z[2])/(z[0]+z[2]-2*z[1]+1e-10)
  vals.append([x,y,X+sub(corr[v,u-1:u+2]),Y+sub(corr[v-1:v+2,u]),pk])
 if len(vals)<5:return [j,n,w,len(vals),0,0,np.nan,np.nan,np.nan]
 z=np.array(vals);p=z[:,:2];q=z[:,2:4]
 M,keep=c.estimateAffinePartial2D(p.copy(),q.copy(),ransacReprojThreshold=2.)
 if M is None:return [j,n,w,len(vals),0,0,np.nan,np.nan,np.nan]
 h=keep.ravel()>0
 if h.sum()>=6 and np.linalg.norm(np.ptp(p[h],axis=0))>=150:matches.extend([[j,n,*row,int(flag)] for row,flag in zip(z,h)])
 pp=p[h]-p[h].mean(0);qq=q[h]-q[h].mean(0)
 ang=np.degrees(np.arctan2((pp[:,0]*qq[:,1]-pp[:,1]*qq[:,0]).sum(),(pp*qq).sum()))
 return [j,n,w,len(vals),h.sum(),np.linalg.norm(np.ptp(p[h],axis=0)),ang,*np.median(q[h]-p[h],axis=0)]
rows=[];matches=[]
for n,w in [(3,14),(1,15)]:
 for j in range(0,181-n,n):rows.append(fit(j,n,w))
pd.DataFrame(rows,columns='j step width found kept span rot dx dy'.split()).to_csv(i+'wide.csv',index=False)
pd.DataFrame(matches,columns='frame step x y X Y peak keep'.split()).to_csv('wide.csv',index=False)
