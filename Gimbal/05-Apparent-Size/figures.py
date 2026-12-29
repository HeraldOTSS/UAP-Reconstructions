"""Rebuild the fourteen figures from extracted audits and the original Navy WMV."""
import os,sys
from pathlib import Path
root,video,outdir=[Path(v).resolve() for v in sys.argv[1:4]]
ffmpeg=sys.argv[4] if len(sys.argv)>4 else 'ffmpeg'
outdir.mkdir(parents=True,exist_ok=True)
os.chdir(root)
sys.path.insert(0,str(root/'Gimbal-Polarity-Audit'))
from measure import decode
sys.argv=[sys.argv[0],str(video),ffmpeg]
raw=decode()
import numpy as np,pandas as pd, matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from scipy.ndimage import gaussian_filter,label
navy='#16334b';teal='#007977';rust='#bb4826';grey='#637484';gold='#946613'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#c6d3d9','text.color':navy,'xtick.color':navy,'ytick.color':navy,'axes.labelcolor':navy,'legend.frameon':False,'axes.titleweight':'bold','axes.titlesize':11,'axes.grid':True,'axes.axisbelow':True,'grid.alpha':.27,'grid.color':'#99adbb','lines.linewidth':2.1})
def fig(n=1,h=2.9,**k):
 return plt.subplots(1,n,figsize=(7.55,h),layout='constrained',**k)
def save(i):
 plt.savefig(f'f{i}.png',dpi=265,pad_inches=.02);plt.close()
def ttl(a,s): a.set_title(s,loc='left',pad=8)
def pct(x):return 100*(x-1)
def med(x):return pd.Series(x).rolling(30,center=True).median()
d=pd.read_csv('Gimbal-Polarity-Audit/frames.csv');g=d.query("method=='60'").set_index('index0').reindex(range(1031));r=pd.read_csv('Gimbal-Polarity-Audit/tracks.csv');T=r.index0/30
import os,sys
os.chdir(root/'Gimbal-Timing-Audit');sys.path.insert(0,os.getcwd())
import setup as s
j,B,L,u=s.geometry('original',-35);t=s.solve(8)[1]
os.chdir(outdir)
def crop(a,i,scale=1,rot=0,axes=False):
 im=raw[i];Y,X=np.indices(im.shape);q=label(im>110 if i<371 else im<15,np.ones((3,3)))[0];cy,cx=np.mean(np.argwhere(q==np.bincount(q.ravel())[1:].argmax()+1),axis=0)
 R=np.hypot(X-cx,Y-cy);z=label(((im>g.threshold[i]) if i<371 else (im<g.threshold[i]))&(R<17),np.ones((3,3)))[0];mask=z==np.bincount(z.ravel())[1:].argmax()+1
 assert mask.sum()==g.area[i]
 from matplotlib.transforms import Affine2D
 w=g.loc[i];tr=Affine2D().translate(-w.cx,-w.cy).scale(scale).rotate_deg(rot)+a.transData
 a.imshow(im,cmap='gray',vmin=0,vmax=180,interpolation='nearest',transform=tr);a.contour(mask,levels=[.5],colors=['#00e7c7' if not rot else '#ff9150'],linewidths=1.1,transform=tr)
 if axes:
  for ang,l in [(w.angle,w.major),(w.angle+90,w.minor)]:
   v=np.array([-1,1])*l/2;a.plot(v*np.cos(np.deg2rad(ang)),v*np.sin(np.deg2rad(ang)),c='#ffb947',lw=1.7)
 a.set(xlim=(-19,19),ylim=(19,-19));a.axis('off')
f,aa=fig(3,2.52)
for a,i,l in zip(aa,[110,744,994],['White-hot','Black-hot','Black-hot']):
 crop(a,i,axes=True);ttl(a,f'{l}   {i/30:.1f} s')
save(1)
def arrow(a,p,q,c):a.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',lw=1.8,color=c))
f,(a,b)=fig(2,3.35,width_ratios=[1.43,1])
for ax in [a,b]:ax.axis('off')
a.set_aspect('equal');a.plot(*j.T,c=navy);a.plot(*t.T,c=rust,lw=3)
for i,l in zip([0,30,77,103],'ABCD'):
 a.plot(*np.stack([j[i],t[i]]).T,c=grey,lw=1,ls='--');a.scatter(*j[i],c=navy);a.text(* (j[i]+[.19,0]),l,va='center',weight='bold')
 b.scatter(0,np.linalg.norm(t[i]-t[0]),color=rust);b.text(.11,np.linalg.norm(t[i]-t[0]),l+'   '+f'{i/3:.1f} s',va='center')
a.text(-7.2,3.25,'Target track',color=rust,weight='bold');a.text(-2.2,-.55,'Fighter',weight='bold');a.set(xlim=(-7.3,.65),ylim=(-.8,6.3))
b.set(xlim=(-1.05,1),ylim=(-.14,1.42));b.plot([0,0],[0,1.27],c=rust,zorder=0)
arrow(b,(-.7,0),(-.7,1.27),teal);arrow(b,(-.28,1.27),(-.28,1.04),rust);b.text(-.8,.65,'Advance',rotation=90,ha='center',va='center',color=teal);b.text(-.36,.98,'Return',ha='center',va='top',color=rust,rotation=90)
ttl(a,'Four camera sightlines');ttl(b,'Target track enlarged')
save(2)
f,aa=fig(3,2.1);y,x=np.mgrid[-40:41,-50:51]
for a,z,t in zip(aa,[((x/33)**2+(y/13)**2<1)*1.,gaussian_filter(((x/29)**2+(y/4)**2<1)*1.,6),np.exp(-.5*((x/18)**2+(y/8)**2))],['Resolved outline','Blur-limited width','Point response']):
 z=z/z.max();a.imshow(z,cmap='gray',vmin=0,vmax=1);a.contour(z,levels=[.3,.6],colors=['#e59a65','#38e6ce'],linewidths=1.1);ttl(a,t);a.axis('off')
save(3)
f,aa=fig(3,2.56)
for a,i,rot,l in zip(aa,[744,744,994],[0,g.angle[994]-g.angle[744],0],['Earlier • 239 pixels','Simulated • ≈295','Later • %d pixels'%g.area[994]]):
 crop(a,i,1.2329**.5 if rot else 1,rot);ttl(a,l)
save(7)
f,a=fig(h=2.15)
for y,(i,k) in enumerate([(700,971),(372,971),(0,311)]):
 a.plot([(i+60)/30,k/30],[y,y],color=grey,lw=1)
 for v in [i,k]:a.barh(y,2,left=v/30,height=.53,color=navy)
a.axvline(371/30,c=rust,ls='--',lw=1.2);a.set(yticks=range(3),yticklabels=['Late subset','Black-hot','White-hot'],xlim=(0,35),xlabel='Seconds from start');save(4)
f,aa=plt.subplots(2,1,figsize=(7.55,5.0),layout='constrained')
for a,(i,k,l) in zip(aa,[(0,371,'White-hot   /   The near path predicts shrinkage'),(372,1031,'Black-hot   /   The near path predicts rapid growth')]):
 for z,c,n in [(g.area,navy,'Measured'),(r.PRI3**-2,rust,'Published 8 NM'),(r['jet24.7']**-2,teal,'Level 24.7 NM')]:
  v=z.iloc[i:k];a.plot(T[i:k],pct((med(v) if c==navy else v)/v.iloc[:60].median()),color=c,label=n,ls='--' if c==teal else '-')
  for st in ([0,311] if not i else [372,700,971]):a.scatter((st+29.5)/30,pct(z.iloc[st:st+60].median()/v.iloc[:60].median()),s=32,color=c,edgecolor="white",linewidth=.65,zorder=5)
 for start in ([0,311] if not i else [700,971]):a.axvspan(start/30,(start+60)/30,color=grey,alpha=.16)
 a.set(xlim=(i/30,k/30),ylabel='Area change (%)');ttl(a,l)
aa[1].legend(loc='upper left',fontsize=9);aa[1].set_xlabel('Seconds from start');save(5)
f,a=fig(h=3.25)
for off,m,c,l in [(-.18,[15.44,8,6.89,.63],navy,'Measured'),(.18,[13.74,-14.04,33.78,25.68],rust,'Revised 7.5 NM')]:
 for y,v in enumerate(m):
  a.barh(y+off,v,height=.32,color=c);a.text(v+(.6 if v>0 else -.6),y+off,f'{v:+.2f}%',ha='left' if v>0 else 'right',va='center',color=c,fontsize=9)
a.set(yticks=range(4),yticklabels=['Whole clip','White-hot','Black-hot','Late subset'],xlim=(-24,44),xlabel='Change in area (%)');a.invert_yaxis();a.axvline(0,color=grey,lw=.8);a.legend(handles=[plt.Rectangle((0,0),1,1,color=c) for c in [navy,rust]],labels=['Measured','Revised 7.5 NM'],loc='upper center',bbox_to_anchor=(.5,1.23),ncol=2,fontsize=9);save(6)
f,a=fig(h=2.18);a.set_aspect('equal');a.axis('off');a.set(xlim=(-16,37),ylim=(-8,8))
for i,(l,m,c,n,ls) in enumerate([(26.52,12.07,navy,'Earlier','--'),(26.52*1.11036,12.07*1.11036,rust,'Expected','-'),(24.95,12.90,teal,'Later','-')]):
 a.add_patch(Ellipse((0,0),l,m,ec=c,fill=False,lw=1.65,ls=ls))
 a.text(17,4.7-i*3,n,color=c,weight='bold');a.text(25.7,4.7-i*3,f'{l:.2f} × {m:.2f} px',color=c)
a.text(17,-5.7,'Length −1.57 px    Width +0.83 px',fontsize=9);save(8)
f,a=fig(h=3.55)
for k,c,n in [('major',rust,'Long diameter'),('minor',teal,'Short diameter'),('area',navy,'Counted area')]:
 v=g[k].iloc[372:];a.plot(T[372:],pct(med(v)/v.iloc[:60].median()),c=c,label=n,ls='--' if k=='area' else '-')
a.axvspan(867/30,924/30,color=grey,alpha=.16);a.axvspan(978/30,996/30,color=gold,alpha=.18);a.set(xlim=(12.4,34.4),ylim=(-10,22),xlabel='Seconds from start',ylabel='Change since black-hot began (%)');a.legend(ncol=3,loc='upper left',bbox_to_anchor=(0,1.17),fontsize=9);a.text(29.85,19,'Rotation',ha='center',fontsize=9);a.text(34.15,16.9,'Disturbance',ha='right',fontsize=9,color=gold);save(9)
f,a=fig(h=2.72);x=pd.read_csv(root/'Gimbal-Timing-Audit/closedpaths.csv').query('id==13').set_index('index0').range
a.plot(T,pct(med(g.area)/g.area.loc[700:759].median()),color=navy,label='Measured, rolling median')
a.plot(x.index/30,pct((x.loc[730]/x)**2),color=rust,label='Curved path fitted to two points')
a.scatter([730/30,1000/30],[0,.6276],c=rust,s=45,zorder=4);a.set(xlim=(23,34.35),ylim=(-18,32),xlabel='Seconds',ylabel='Area change (%)');a.legend(fontsize=9,loc='upper left');a.text(25.6,-7.7,'Predicted dip of 14.3%',color=rust);a.axvspan(1000/30,34.35,color=grey,alpha=.17);save(11)
f,a=fig(h=2.65);z=pd.read_csv(root/'Gimbal-Ellipse-Review-Audit/wide.csv.gz').query('10<=closure<=20');a.hist(z.late,bins=np.arange(18,85,2),color=teal,edgecolor='white');a.axvline(.6276,c=navy);a.text(2.2,610,'Measured\n+0.63%',weight='bold');a.axvline(z.late.min(),color=rust,ls='--');a.set(xlim=(-1,84),xlabel='Predicted late area growth (%)',ylabel='Paths per 2-point bin');a.text(49,520,'Lowest prediction\n+18.06%',c=rust,weight='bold');a.axvspan(.6276,z.late.min(),color=rust,alpha=.08);a.text(9.3,205,'No qualifying\npath',ha='center',size=9,c=rust);save(10)
from matplotlib.patches import Arc
f,(a,b)=fig(2,3.55,width_ratios=[1.16,1])
p=j[79]+8*B[79];q=j[100]+7.923*B[100];h=np.array([-7.96863,5.53181])
for ax in [a,b]:ax.axis('off');ax.set_aspect('equal')
for v,w,c in [(j[79],p,navy),(j[100],q,rust),(j[100],h,teal)]:
 a.plot(*np.stack([v,w]).T,c=c,lw=1.55);a.scatter(*w,c=c,s=24)
a.set(xlim=(-8.6,.6),ylim=(.7,7));a.text(-8.3,6.65,'Target positions');a.scatter(*j[79],color=navy,s=28);a.scatter(*j[100],color=rust,s=28);a.text(-2.2,.9,'Fighter at 26.3 s',fontsize=9);a.text(-.92,2.4,'33.3 s',fontsize=9,color=rust)
a.add_patch(Arc(j[100],8,8,theta1=146.72,theta2=152.81,color=rust,lw=1.5));a.text(-4.95,2.77,'6.1° left',color=rust,weight='bold',size=9)
b.set(xlim=(-8.55,-6.67),ylim=(5.05,6.79))
xx=np.array([-8.55,-6.67]);yy=p[1]+(xx-p[0])*(p[1]-h[1])/(p[0]-h[0])
b.fill_between(xx,yy,7,color=rust,alpha=.07);b.plot(xx,yy,color=grey,ls='--',lw=1)
for w,c in [(q,rust),(h,teal)]:arrow(b,p,w,c)
b.scatter(*p,c=navy,s=38);arrow(b,(-8.08,6.06),(-8.35,6.45),navy);b.text(-8.48,6.56,'Upwind',size=9);b.text(-7.93,6.42,'Recorded bearing',color=rust,fontsize=9);b.text(-7.14,5.96,'Start',fontsize=9);b.text(-8.47,5.67,'Shifted\nbearing',color=teal,fontsize=9);b.text(-7.89,5.46,'Zero upwind progress',rotation=35,size=8.5,color=grey,va='top')
ttl(a,'Two fighter positions');ttl(b,'Target displacement');save(12)
z=pd.read_csv(root/'Gimbal-Ellipse-Review-Audit/response.csv').groupby('path').localarea.agg(['min','median','max'])
f,a=fig(h=3.05)
for k,c,y,n,base in [('PRI3',rust,3,'Near',23.29),('jet24.7',teal,2,'Distant',2.54),('PRI3',rust,1,'Near',None),('jet24.7',teal,0,'Distant',None)]:
 v=base or z.loc[k,'median'];a.barh(y,v,height=.48,color=c)
 if not base:
  lo,hi=z.loc[k,['min','max']];a.errorbar(v,y,xerr=[[v-lo],[hi-v]],fmt='o',ms=5,mfc='white',mec=navy,color=navy,capsize=5,lw=1.75,zorder=6)
 a.text((base or hi)+.45,y,f'{v:.2f}%',va='center',color=c,weight='bold')
a.axvline(.6276,color=navy,ls='--',lw=1.65);a.axhline(1.5,c=grey,lw=.6)
a.set(yticks=[3,2,1,0],yticklabels=['Geometric   •   8 NM','24.7 NM','Optical   •   8 NM','24.7 NM'],xlim=(-2,28),xlabel='Late area growth (%)',ylim=(-.53,3.6))
ttl(a,'Dashed line   /   Measured growth of 0.63%');save(14)
f,a=fig(h=2.75);y=np.arange(3)
for m,o,c,l in [([9.55,3.96,2.87],-.17,rust,'Published 8 NM'),([2.36,3.20,3.83],.17,teal,'Level 24.7 NM')]:
 a.barh(y+o,m,height=.29,color=c,label=l)
 for j,v in enumerate(m):a.text(v+.12,j+o,f'{v:.2f}',va='center',size=9,color=c)
a.set(yticks=y,yticklabels=['Inverse square','Inverse range','Point response'],xlabel='Mean absolute area error (%)',xlim=(0,11));a.invert_yaxis();a.legend(loc='lower right',fontsize=9);ttl(a,"Black-hot area only   •   Lower error is better");save(13)
