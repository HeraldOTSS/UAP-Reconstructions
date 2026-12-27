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
M={i:register(i) for i in range(1199,1215)}
V={i:warp(B[i],m) for i,(m,k) in M.items()}
def bg(f):return np.hstack([f[360:660:3,280:890:3].ravel(),f[335:426:3,930:1220:3].ravel()])
def tr(f):return f[194:316,405:1250].copy()
def feat(f):
 g=tr(f);g[:27,540:]=0
 return g
def line(f):
 u=cv2.blur(f,(21,3))
 return u-(np.roll(u,9,0)+np.roll(u,-9,0))/2
def roi(f):
 q=f[199:311,425:1250].copy()
 q[:25,520:]=0
 return q
L={i:roi(line(f)) for i,f in {**V,**{j:B[j] for j in G}}.items()}
def save(name,head,rows):
 import csv
 with open(name+'.csv','w',newline='') as h:
  wr=csv.writer(h);wr.writerow(head.split());wr.writerows(rows)
align=[]
for i in V:
 for j in range(i+7346,i+7353):
  align.append([i,j,corr(bg(V[i]),bg(B[j])),corr(L[i],L[j])])
save('alignment','west public background trace_area',align)
save('transforms','west inliers a b tx c d ty',[[i,k,*m.flatten()] for i,(m,k) in M.items()])
# two-fold held-out horizontal blocks
rows=[]
for width in [40,64,96]:
 for i in range(1206,1213):
  J=list(range(i+7347,i+7352))
  y,x=np.indices(L[i].shape);x+=425;y+=199
  mask=(abs(y-(213+.1*(x-600)))<36)&~((x>=945)&(y<224))
  for fold in [0,1]:
   train=mask&((x//width)%2==fold);test=mask&~train
   cand=[]
   for j in J:
    for k in range(11 if j!=J[-1] else 1):
     f=L[j]*(1-k/10)+L.get(j+1,L[j])*(k/10)
     cand.append((corr(L[i][train],f[train]),j,k/10,corr(L[i][test],f[test])))
   u=max(c for c in cand if c[2]==0);v=max(cand)
   rows.append([width,i,fold,u[1],u[3],v[1],v[2],v[3],v[3]-u[3]])
save('blend','block west train_fold single single_test first second_weight blend_test gain',rows)
def delta(u):return u-(np.roll(u,1,0)+np.roll(u,-1,0))/2
pairs=[]
for i,j,x,y in [(1206,8555,485,218),(1206,8555,655,212),(1207,8556,720,217),(1208,8557,850,233),(1209,8558,989,257),(1210,8559,1052,266),(1211,8561,1110,269)]:
 def test(u,v,x,y,rx,ry):
  k=np.s_[y-ry:y+ry,x-rx:x+rx]
  z=delta(u.astype(float))[k];zz=delta(v.astype(float))[k]
  return corr(z,zz),z.std(),zz.std()
 p,q=np.rint(cv2.invertAffineTransform(M[i][0])@np.array([x,y,1])*1.5).astype(int)
 pairs.append([i,j,x,y,p,q,*test(G[j],G[j+1],x,y,28,8),*test(w[i-1139],w[i-1138],p,q,42,12)])
save('pairs','west public x y west_x west_y pub_r pub_sd1 pub_sd2 west_r west_sd1 west_sd2',pairs)
def brightness(seq,boxes,name):
 data=[]
 for i,f in enumerate(seq):
  values=[]
  for x,y,r,s in boxes:
   patch=f[y:y+s,x:x+r].astype(float)
   values.append(np.percentile(patch,95)-np.median(patch))
  data.append([i+ (1139 if name=='west' else 8430),*values])
 save(name+'_brightness','frame '+('top_left top_right center bottom_left bottom_right' if name=='west' else 'center'),data)
brightness(w,[(43,179,111,40),(1541,99,123,54),(903,470,85,81),(42,886,140,132),(1390,780,115,209)],'west')
brightness(a,[(605,326,70,68)],'public')
# measure locally within matched candidate windows
components=[]
for i,j in zip(range(1206,1210),range(8555,8559)):
 l,r={8555:(454,692),8556:(567,810),8557:(698,931),8558:(825,1022)}[j]
 for x in [l+22,r-22]:
  yy=int(213+.1*(x-600))
  def peaks(k):
   patch=L[k][max(0,yy-25-199):yy+26-199,x-36-425:x+37-425]
   v,u=np.unravel_index(patch.argmax(),patch.shape)
   return x-36+u,max(199,yy-25)+v,patch.max()
  components.append([i,j,x,yy,*peaks(j),*peaks(i)])
save('features','west public center_x center_y pub_x pub_y pub_response west_x west_y west_response',components)
bands=[]
for i in range(1204,1214):
 for y in [330,420,510,600]:
  for j in range(i+7346,i+7353):
   band=lambda f:np.hstack([f[y:y+72,280:580],f[y:y+72,705:885]])
   bands.append([i,y,j,corr(band(V[i]),band(B[j]))])
save('bands','west row public correlation',bands)
import matplotlib.pyplot as plt
fig,axes=plt.subplots(7,2,figsize=(12,7.6),layout='constrained')
for k,i in enumerate(range(1205,1212)):
 for ax,j,f in zip(axes[k],[i+7349,i],[B[i+7349],V[i]]):
  q=f[192:316,420:1250]
  ax.imshow(q,cmap='gray',vmin=-np.percentile(q,99.5)*.8,vmax=np.percentile(q,99.5)*1.4,aspect='auto',extent=[420,1250,316,192])
  ax.set_yticks([]);ax.set_xticks([] if k!=6 else np.arange(500,1250,100))
  ax.set_ylabel(str(j),rotation=0,labelpad=20,va='center')
  if k==6:ax.set_xlabel('Horizontal position in public-release pixels')
axes[0,0].set_title('Government release')
axes[0,1].set_title('Corbell footage in West’s edit')
fig.suptitle('PR051   |   Departure at a fixed frame offset',fontsize=17)
fig.text(.01,-.035,'Background-aligned crops with local contrast enhanced separately. Rows use a fixed offset of 7,349 frames. Timing can differ by region.',fontsize=10)
fig.savefig('PR051-Paired.png',dpi=155,bbox_inches='tight')
