import os,hashlib,subprocess,urllib.request,csv
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter1d as smooth
import matplotlib.pyplot as plt
def source(file,url,digest):
 if not os.path.exists(file):urllib.request.urlretrieve(url,file)
 assert hashlib.sha256(open(file,'rb').read()).hexdigest()==digest
source('public.mp4','https://assets.realufo.org/videos/wargov/DOD_111719715.mp4','b35f5e5472fcef03a7e662d09a1964dfd81a4559d2595c1d416d0ea35463ffb1')
source('87595.mp4','https://www.metabunk.org/data/video/87/87595-4b487987d300110d563759c61798cd86.mp4?hash=PMghpMwAZr','511cd4841a62f1c139204009e780a69d41517bace1644a1e3dd7428212233414')
def frames(file,t,n,h,w):
 b=subprocess.check_output(['ffmpeg','-threads','4','-v','error','-ss',str(t),'-i',file,'-vf','format=gray','-frames:v',str(n),'-fps_mode','passthrough','-f','rawvideo','-'])
 return np.frombuffer(b,np.uint8).reshape(n,h,w)
P=frames('public.mp4',186,90,720,1280)
L=frames('public.mp4',285,14,720,1280)
groups=[('Earlier • moving right',P,5580,[(8,724,343),(10,797,341),(12,879,339),(14,965,337),(16,1050,333)]),
 ('Earlier • moving left',P,5580,[(74,1090,320),(76,970,320),(78,880,320),(80,795,320),(82,725,320)]),
 ('Final • moving right',L,8550,[(5,570,218),(6,690,223),(7,810,230),(8,930,234),(9,1060,242)])]
fig,axes=plt.subplots(1,3,figsize=(15,5.6))
rows=[]
for k,(title,a,base,centers) in enumerate(groups):
 ax=axes[k]
 strips=[]
 for i,x,y in centers:
  r=155 if k==2 else 70
  f=a[i].astype(float)
  g=f-smooth(f,17,axis=0)
  Y,X=np.mgrid[y-22:y+23,x-r:min(1280,x+r+1)]
  u=155 if k==2 else 270
  strips.append(f[u:u+160])
  for cut in (10,16,22,28):
   w=np.maximum(0,g[Y,X]-cut)
   w[(X<680)&(X>600)&(Y>320)]=0
   if i in (10,12) and k==0:w[(X<750)&(Y>=345)]=0
   cx,cy=[(v*w).sum()/w.sum() for v in (X,Y)]
   def band(x):
    if k==2:return 320+np.argmax(np.gradient(smooth(f[:,x:x+195].mean(1),15))[320:680])
    return 35+np.argmin(smooth(f[:,x:x+60].mean(1),5)[35:150])
   cdf=w.sum(0).cumsum()/w.sum()
   lo,hi=np.searchsorted(cdf,[.05,.95])
   rows.append([k,base+i,cut,x,y,cx,cy,band(265 if k==2 else 285),band(700 if k==2 else 335),hi-lo])
   if cut==16:
    row=len(strips)-1
    ax.plot([cx,cx],[row*160+cy-u-47,row*160+cy-u-26],color='#ffb31a',lw=2.3)
    ax.text(22,row*160+89,str(base+i),color='white',fontsize=10,bbox=dict(facecolor='black',edgecolor='none',pad=2))
    end=cx
    if row==0:start=cx
 ax.imshow(np.vstack(strips),cmap='gray',vmin=0,vmax=255,aspect='auto')
 for j in range(1,5):ax.axhline(j*160,color='white',lw=1)
 ax.set_title(title,fontsize=15,pad=12,weight='bold',color='#17354b')
 ax.set_xticks([]);ax.set_yticks([])
 ax.set_xlabel(f'{end-start:+.0f} px in {(centers[-1][0]-centers[0][0])/30:.3f} s',fontsize=14,labelpad=10)
for k in range(3):
 for cut in (10,16,22,28):
  g=[r for r in rows if r[0]==k and r[2]==cut]
  print(k,cut,np.round(np.subtract(g[-1][5:],g[0][5:]),1))
with open('positions.csv','w',newline='') as h:
 c=csv.writer(h);c.writerow('group public_frame cutoff search_x search_y center_x center_y band1_y band2_y span90'.split());c.writerows(rows)
fig.subplots_adjust(left=.025,right=.975,bottom=.22,top=.76,wspace=.065)
fig.text(.025,.91,'PR051   |   The earlier pass also produced a horizontal streak',fontsize=22,weight='bold',color='#17354b')
fig.text(.025,.045,'Public release, zero-based frames. Gold ticks mark estimated brightness centers. Each strip spans 1,280 pixels.\nThe earlier panels sample every other frame. The final panel samples every frame. Elapsed times refer to playback.',fontsize=11,color='#354e60')
fig.savefig('PR051-Control.png',dpi=150)
for t,b,ids in [(24,1439,[28,36,40,44,48,52,56,60,72,80,96,112]),(26,1559,[0,16,20,22,26,32,34,36,40,50,62,64,70,78,88]),(72,4316,[25,31,33,35,37,39,41,43,45,47,49,51,55,59])]:
 a=frames('87595.mp4',t,max(ids)+1,1080,1920)
 o=Image.new('L',(1490,len(ids)*162))
 for j,i in enumerate(ids):
  y=j*162
  ImageDraw.Draw(o).text((4,y+60),str(b+i),255)
  o.paste(Image.fromarray(a[i,147:299,35:318]),(55,y))
  o.paste(Image.fromarray(a[i,180:660]).resize((640,160)),(345,y))
  o.paste(Image.fromarray(a[i,745:1055,1410:1900]).resize((246,155)),(1000,y))
  o.paste(Image.fromarray(a[i,751:855,1660:1890]),(1255,y+22))
 o.save('HUD-'+str(t)+'.png')
 del a
for name,a,base,n,u in [('early',P,5580,90,255),('final',L,8550,14,170)]:
 for start in range(0,n,15):
  o=Image.new('L',(1340,140*min(15,n-start)))
  for j,f in enumerate(a[start:start+15]):
   ImageDraw.Draw(o).text((5,j*140+60),str(base+start+j),255)
   o.paste(Image.fromarray(f[u:u+139]),(60,j*140))
  o.save(name+str(start)+'.png')

for k in range(3):
 for cut in (10,16,22,28):
  g=[r for r in rows if r[0]==k and r[2]==cut]
  v=abs(g[-1][5]-g[0][5])*30/(g[-1][1]-g[0][1])
  print(k,cut,[int(r[-1]) for r in g],round(np.median([r[-1] for r in g])/v*1000,1))
