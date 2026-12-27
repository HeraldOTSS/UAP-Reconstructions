import os,hashlib,subprocess,urllib.request,csv
import numpy as np
from scipy.ndimage import gaussian_filter1d as smooth
import matplotlib.pyplot as plt
def source(file,url,digest):
 if not os.path.exists(file):urllib.request.urlretrieve(url,file)
 assert hashlib.sha256(open(file,'rb').read()).hexdigest()==digest
source('public.mp4','https://assets.realufo.org/videos/wargov/DOD_111719715.mp4','b35f5e5472fcef03a7e662d09a1964dfd81a4559d2595c1d416d0ea35463ffb1')
def frames(file,t,n,h,w):
 b=subprocess.check_output(['ffmpeg','-threads','4','-v','error','-ss',str(t),'-i',file,'-vf','format=gray','-frames:v',str(n),'-fps_mode','passthrough','-f','rawvideo','-'])
 return np.frombuffer(b,np.uint8).reshape(n,h,w)
P=frames('public.mp4',186,90,720,1280)
L=frames('public.mp4',285,14,720,1280)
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
def scale(a,factor):
 return norm(np.interp(X/factor,X,a,left=0,right=0))
def write(file,header,rows):
 with open(file+'.csv','w',newline='') as h:
  w=csv.writer(h);w.writerow(header.split());w.writerows(rows)
def box(width):return norm(np.clip(width/2+.5-np.abs(X),0,1))
summary=[];data=[];profiles=[]
for cut in (16,10,22,28):
 for pad in (0,20,40):
  early=[measure(k,cut,pad) for k in (0,1)]
  for train in ((0,1),(0,),(1,)):
   samples=[(row,s) for k in train for rows,s in [early[k]] for row in rows]
   T=np.median([row[2]/abs(s) for row,s in samples])/.9
   fixed=np.median([row[2] for row,s in samples])
   # Only this step uses the final event for the first time in each fit.
   test,speed=measure(2,cut,pad)
   pred={'shared':box(speed*T),'template':np.mean([scale(row[3],speed/s) for row,s in samples],axis=0),
         'one_frame':box(speed/30),'constant_width':box(fixed/.9)}
   full=cut==16 and pad==0 and len(train)==2
   if full:
    for k,(rows,s) in enumerate(early+[(test,speed)]):
     for frame,cx,width,p in rows:data.append([k,frame,cx,s,width,abs(s)*T*.9])
    primary=(test,speed,pred,T)
    for j,x in enumerate(X):profiles.append([x]+[row[3][j] for row in test]+[p[j] for p in pred.values()])
   for name,p in pred.items():
    widths=np.array([row[2] for row in test])
    pw=.9*T*speed if name=='shared' else span(p)
    overlap=[np.minimum(row[3],p).sum() for row in test]
    summary.append([cut,pad,str(train),name,T*1000,speed,pw,np.median(widths),np.mean(abs(widths-pw)),np.mean(overlap),np.minimum(np.mean([row[3] for row in test],0),p).sum()])
write('summary','cut pad train model shared_box_ms speed_px_s predicted_px observed_median_px mae_px mean_overlap pooled_overlap',summary)
write('frames','group frame center_x speed_px_s width90 box_width90',data)
write('profiles','offset 8555 8556 8557 8558 8559 shared template one_frame constant_width',profiles)
for row in summary:
 if (row[0:2]==[16,0] or row[2]=='(0, 1)' and row[3]=='shared') and (row[3]=='shared' or row[2]=='(0, 1)'):print(*row[:4],np.round(row[4:],3))
test,speed,pred,T=primary
ids=np.array([row[0] for row in test])
local=np.gradient([row[1] for row in test],ids/30)
widths=np.array([row[2] for row in test])
lp=.9*T*local
print("Local",lp,abs(lp-widths).mean())
write('local','frame measured_px local_px_s predicted_px difference_px',zip(ids,widths,local,lp,lp-widths))
navy='#14344b';teal='#007c77';red='#bd4c23'
fig,(a,b)=plt.subplots(1,2,figsize=(13,5.9))
fig.subplots_adjust(left=.075,right=.975,bottom=.245,top=.74,wspace=.27)
fig.text(.04,.91,'PR051   /   How well do the earlier streaks predict the last one?',fontsize=20,color=navy,weight='bold')
fig.text(.04,.843,'The model uses the final image speed. Its blur duration comes from the two earlier passes.',fontsize=13,color=navy)
for ax in (a,b):
 ax.spines[['top','right','left']].set_visible(False)
 ax.grid(axis='y',color='#dfe6ea');ax.set_axisbelow(True);ax.tick_params(length=0,pad=7)
a.plot(ids,widths,'o-',color=teal,lw=2.6,label='Measured')
a.axhline(.9*T*speed,color=red,lw=2,label='Mean speed')
a.plot(ids,lp,'--',color=navy,lw=1.8,label='Local speed')
a.set(xticks=ids,ylim=(190,300),ylabel='Width in pixels',xlabel='Public video frame')
a.set_title('Width containing 90% of the signal',loc='left',weight='bold',color=navy,pad=12)
a.legend(frameon=False,ncol=3,fontsize=9,loc='upper center')
for _,_,_,p in test:b.plot(X,smooth(p,3)*100,color='#b5c5cf',lw=1,alpha=.75)
b.plot(X,smooth(np.mean([row[3] for row in test],0),3)*100,color=teal,lw=2.4,label='Five-frame average')
b.plot(X,pred['shared']*100,color=red,lw=2,label='Uniform blur')
b.set(xlim=(-175,175),ylim=(0,1.25),xlabel='Pixels from the brightness center',ylabel='Share of signal per pixel (%)')
b.set_title('Where the brightness falls',loc='left',weight='bold',color=navy,pad=12)
b.legend(frameon=False,ncol=2,fontsize=10)
fig.text(.04,.065,'Gray lines show individual frames. Measured profiles are centered and smoothed for display.\nThe model predicts approximate width more reliably than the brightness pattern within each streak.',fontsize=11,color=navy)
fig.savefig('PR051-Blur-Test.png',dpi=155)
